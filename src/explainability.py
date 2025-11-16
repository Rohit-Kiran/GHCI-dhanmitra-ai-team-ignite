"""
DhanMitra AI - Explainability Module
Generate human-readable explanations for model predictions using SHAP and LIME.
"""

import os
import sys
from pathlib import Path
import numpy as np
from typing import List, Dict, Tuple

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model import TransactionClassifier
from config.settings import MODEL_DIR


class ExplainabilityEngine:
    """Generate explanations for model predictions."""
    
    def __init__(self, classifier: TransactionClassifier):
        """
        Initialize explainability engine.
        
        Args:
            classifier: Trained TransactionClassifier instance
        """
        self.classifier = classifier
        self.feature_names = None
    
    def explain_logistic_regression(self, text: str, top_n: int = 5) -> Dict:
        """
        Explain prediction using logistic regression coefficients.
        
        Args:
            text: Transaction description
            top_n: Number of top contributing tokens to show
            
        Returns:
            Dictionary with explanation details
        """
        if self.classifier.classifier is None:
            raise ValueError("Model not trained")
        
        # Get prediction
        pred_label, confidence, all_probs = self.classifier.predict_single(text)
        
        # Get embedding for text
        embedding = self.classifier.generate_embeddings([text], use_cache=False)[0]
        
        # Get coefficients for predicted class
        pred_class_idx = list(self.classifier.label_encoder.classes_).index(pred_label)
        
        # For logistic regression, coefficients indicate feature importance
        coefficients = self.classifier.classifier.coef_[pred_class_idx]
        
        # Calculate feature contributions (coefficient * feature value)
        contributions = coefficients * embedding
        
        # Get top positive and negative contributions
        top_positive_idx = np.argsort(contributions)[-top_n:][::-1]
        top_negative_idx = np.argsort(contributions)[:top_n]
        
        # Tokenize text for display
        tokens = text.split()
        
        explanation = {
            'text': text,
            'predicted_category': pred_label,
            'confidence': confidence,
            'all_probabilities': all_probs,
            'top_positive_features': [
                {
                    'feature_idx': int(idx),
                    'contribution': float(contributions[idx])
                }
                for idx in top_positive_idx
            ],
            'top_negative_features': [
                {
                    'feature_idx': int(idx),
                    'contribution': float(contributions[idx])
                }
                for idx in top_negative_idx
            ],
            'tokens': tokens,
            'explanation_text': self._generate_text_explanation(
                text, pred_label, confidence, tokens, contributions
            )
        }
        
        return explanation
    
    def explain_with_lime(self, text: str, num_features: int = 10) -> Dict:
        """
        Explain prediction using LIME (Local Interpretable Model-agnostic Explanations).
        
        Args:
            text: Transaction description
            num_features: Number of features to include in explanation
            
        Returns:
            Dictionary with LIME explanation
        """
        try:
            from lime.lime_text import LimeTextExplainer
        except ImportError:
            return {
                'error': 'LIME not available. Install with: pip install lime',
                'explanation_text': 'LIME explanation not available'
            }
        
        # Get prediction
        pred_label, confidence, all_probs = self.classifier.predict_single(text)
        
        # Create LIME explainer
        explainer = LimeTextExplainer(
            class_names=self.classifier.label_encoder.classes_.tolist()
        )
        
        # Define prediction function for LIME
        def predict_proba(texts):
            embeddings = self.classifier.generate_embeddings(texts, use_cache=False)
            return self.classifier.classifier.predict_proba(embeddings)
        
        # Generate explanation
        exp = explainer.explain_instance(
            text,
            predict_proba,
            num_features=num_features,
            top_labels=3
        )
        
        # Get explanation for predicted class
        pred_class_idx = list(self.classifier.label_encoder.classes_).index(pred_label)
        
        # Extract feature weights
        feature_weights = exp.as_list(label=pred_class_idx)
        
        explanation = {
            'text': text,
            'predicted_category': pred_label,
            'confidence': confidence,
            'all_probabilities': all_probs,
            'feature_weights': [
                {'feature': feature, 'weight': float(weight)}
                for feature, weight in feature_weights
            ],
            'explanation_text': self._generate_lime_explanation(
                text, pred_label, confidence, feature_weights
            )
        }
        
        return explanation
    
    def explain_with_shap(self, text: str, background_samples: List[str] = None) -> Dict:
        """
        Explain prediction using SHAP (SHapley Additive exPlanations).
        
        Args:
            text: Transaction description
            background_samples: Background dataset for SHAP (optional)
            
        Returns:
            Dictionary with SHAP explanation
        """
        try:
            import shap
        except ImportError:
            return {
                'error': 'SHAP not available. Install with: pip install shap',
                'explanation_text': 'SHAP explanation not available'
            }
        
        # Get prediction
        pred_label, confidence, all_probs = self.classifier.predict_single(text)
        
        # Generate embedding
        text_embedding = self.classifier.generate_embeddings([text], use_cache=False)
        
        # Use background samples for SHAP
        if background_samples is None:
            # Use mean embedding as background
            background = np.zeros((1, text_embedding.shape[1]))
        else:
            background = self.classifier.generate_embeddings(
                background_samples, use_cache=False
            )
        
        # Create SHAP explainer
        explainer = shap.KernelExplainer(
            model=self.classifier.classifier.predict_proba,
            data=background
        )
        
        # Calculate SHAP values
        shap_values = explainer.shap_values(text_embedding)
        
        # Get SHAP values for predicted class
        pred_class_idx = list(self.classifier.label_encoder.classes_).index(pred_label)
        
        if isinstance(shap_values, list):
            class_shap_values = shap_values[pred_class_idx][0]
        else:
            class_shap_values = shap_values[0]
        
        # Get top contributing features
        top_features_idx = np.argsort(np.abs(class_shap_values))[-10:][::-1]
        
        explanation = {
            'text': text,
            'predicted_category': pred_label,
            'confidence': confidence,
            'all_probabilities': all_probs,
            'top_shap_features': [
                {
                    'feature_idx': int(idx),
                    'shap_value': float(class_shap_values[idx])
                }
                for idx in top_features_idx
            ],
            'explanation_text': self._generate_shap_explanation(
                text, pred_label, confidence, class_shap_values
            )
        }
        
        return explanation
    
    def _generate_text_explanation(self, text: str, pred_label: str, 
                                  confidence: float, tokens: List[str],
                                  contributions: np.ndarray) -> str:
        """Generate text explanation from logistic regression weights."""
        
        explanation_parts = []
        
        # Confidence level
        if confidence > 0.8:
            explanation_parts.append(f"This transaction is strongly classified as '{pred_label}'")
        elif confidence > 0.6:
            explanation_parts.append(f"This transaction is likely '{pred_label}'")
        else:
            explanation_parts.append(f"This transaction is tentatively classified as '{pred_label}'")
        
        # Key tokens
        if tokens:
            key_tokens = tokens[:min(3, len(tokens))]
            keywords_str = ', '.join([f"'{t}'" for t in key_tokens])
            explanation_parts.append(
                f"because the keywords {keywords_str} "
                f"strongly align with the '{pred_label}' category"
            )
        
        # Confidence score
        explanation_parts.append(f"with {confidence:.1%} confidence")
        
        return ". ".join(explanation_parts) + "."
    
    def _generate_lime_explanation(self, text: str, pred_label: str,
                                  confidence: float, feature_weights: List[Tuple]) -> str:
        """Generate text explanation from LIME feature weights."""
        
        # Get most important features
        positive_features = [(f, w) for f, w in feature_weights if w > 0][:3]
        
        explanation_parts = [
            f"Tagged as '{pred_label}' (confidence: {confidence:.1%})"
        ]
        
        if positive_features:
            feature_names = [f.strip() for f, _ in positive_features]
            features_str = ', '.join([f"'{f}'" for f in feature_names])
            explanation_parts.append(
                f"because tokens {features_str} "
                f"contribute most strongly to this classification"
            )
        
        return ". ".join(explanation_parts) + "."
    
    def _generate_shap_explanation(self, text: str, pred_label: str,
                                  confidence: float, shap_values: np.ndarray) -> str:
        """Generate text explanation from SHAP values."""
        
        explanation_parts = [
            f"Classified as '{pred_label}' with {confidence:.1%} confidence"
        ]
        
        # Count positive and negative contributions
        positive_count = np.sum(shap_values > 0)
        negative_count = np.sum(shap_values < 0)
        
        explanation_parts.append(
            f"based on {positive_count} supporting features and {negative_count} opposing features"
        )
        
        return ". ".join(explanation_parts) + "."


def main():
    """Test explainability module."""
    print("\n" + "=" * 80)
    print("DhanMitra AI - Explainability Module Test")
    print("=" * 80)
    
    # Load model
    print("\n📦 Loading model...")
    classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
    
    try:
        classifier.load()
    except FileNotFoundError:
        print("❌ Model not found. Please train the model first: python src/train.py")
        return
    
    # Initialize explainability engine
    engine = ExplainabilityEngine(classifier)
    
    # Test samples
    test_samples = [
        "Starbucks Coffee Shop Payment",
        "Amazon Online Shopping Electronics",
        "Uber Ride to Airport",
    ]
    
    print("\n🔍 Generating Explanations:")
    print("-" * 80)
    
    for sample in test_samples:
        print(f"\n📝 Text: {sample}")
        print("-" * 80)
        
        # Logistic regression explanation
        lr_exp = engine.explain_logistic_regression(sample)
        print(f"\n  Logistic Regression Explanation:")
        print(f"  {lr_exp['explanation_text']}")
        
        # LIME explanation
        lime_exp = engine.explain_with_lime(sample)
        if 'error' not in lime_exp:
            print(f"\n  LIME Explanation:")
            print(f"  {lime_exp['explanation_text']}")
            print(f"\n  Top Contributing Features:")
            for feat in lime_exp['feature_weights'][:5]:
                print(f"    - {feat['feature']:30s} weight: {feat['weight']:+.4f}")


if __name__ == "__main__":
    main()
