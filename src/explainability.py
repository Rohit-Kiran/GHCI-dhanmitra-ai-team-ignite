
import os
import sys
from pathlib import Path
import numpy as np
from typing import List, Dict, Tuple

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model import TransactionClassifier
from config.settings import MODEL_DIR

class ExplainabilityEngine:
    
    def __init__(self, classifier: TransactionClassifier):
        self.classifier = classifier
        self.feature_names = None
    
    def explain_logistic_regression(self, text: str, top_n: int = 5) -> Dict:
        if self.classifier.classifier is None:
            raise ValueError("Model not trained")
        
        pred_label, confidence, all_probs = self.classifier.predict_single(text)
        
        embedding = self.classifier.generate_embeddings([text], use_cache=False)[0]
        
        pred_class_idx = list(self.classifier.label_encoder.classes_).index(pred_label)
        
        coefficients = self.classifier.classifier.coef_[pred_class_idx]
        
        contributions = coefficients * embedding
        
        top_positive_idx = np.argsort(contributions)[-top_n:][::-1]
        top_negative_idx = np.argsort(contributions)[:top_n]
        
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
        try:
            from lime.lime_text import LimeTextExplainer
        except ImportError:
            return {
                'error': 'LIME not available. Install with: pip install lime',
                'explanation_text': 'LIME explanation not available'
            }
        
        pred_label, confidence, all_probs = self.classifier.predict_single(text)
        
        explainer = LimeTextExplainer(
            class_names=self.classifier.label_encoder.classes_.tolist()
        )
        
        def predict_proba(texts):
            embeddings = self.classifier.generate_embeddings(texts, use_cache=False)
            return self.classifier.classifier.predict_proba(embeddings)
        
        exp = explainer.explain_instance(
            text,
            predict_proba,
            num_features=num_features,
            top_labels=3
        )
        
        pred_class_idx = list(self.classifier.label_encoder.classes_).index(pred_label)
        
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
        try:
            import shap
        except ImportError:
            return {
                'error': 'SHAP not available. Install with: pip install shap',
                'explanation_text': 'SHAP explanation not available'
            }
        
        pred_label, confidence, all_probs = self.classifier.predict_single(text)
        
        text_embedding = self.classifier.generate_embeddings([text], use_cache=False)
        
        if background_samples is None:
            background = np.zeros((1, text_embedding.shape[1]))
        else:
            background = self.classifier.generate_embeddings(
                background_samples, use_cache=False
            )
        
        explainer = shap.KernelExplainer(
            model=self.classifier.classifier.predict_proba,
            data=background
        )
        
        shap_values = explainer.shap_values(text_embedding)
        
        pred_class_idx = list(self.classifier.label_encoder.classes_).index(pred_label)
        
        if isinstance(shap_values, list):
            class_shap_values = shap_values[pred_class_idx][0]
        else:
            class_shap_values = shap_values[0]
        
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
        
        explanation_parts = []
        
        if confidence > 0.8:
            explanation_parts.append(f"This transaction is strongly classified as '{pred_label}'")
        elif confidence > 0.6:
            explanation_parts.append(f"This transaction is likely '{pred_label}'")
        else:
            explanation_parts.append(f"This transaction is tentatively classified as '{pred_label}'")
        
        if tokens:
            key_tokens = tokens[:min(3, len(tokens))]
            keywords_str = ', '.join([f"'{t}'" for t in key_tokens])
            explanation_parts.append(
                f"because the keywords {keywords_str} "
                f"strongly align with the '{pred_label}' category"
            )
        
        explanation_parts.append(f"with {confidence:.1%} confidence")
        
        return ". ".join(explanation_parts) + "."
    
    def _generate_lime_explanation(self, text: str, pred_label: str,
                                  confidence: float, feature_weights: List[Tuple]) -> str:
        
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
        
        explanation_parts = [
            f"Classified as '{pred_label}' with {confidence:.1%} confidence"
        ]
        
        positive_count = np.sum(shap_values > 0)
        negative_count = np.sum(shap_values < 0)
        
        explanation_parts.append(
            f"based on {positive_count} supporting features and {negative_count} opposing features"
        )
        
        return ". ".join(explanation_parts) + "."

def main():
    print("\n" + "=" * 80)
    print("DhanMitra AI - Explainability Module Test")
    print("=" * 80)
    
    print("\n📦 Loading model...")
    classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
    
    try:
        classifier.load()
    except FileNotFoundError:
        print("❌ Model not found. Please train the model first: python src/train.py")
        return
    
    engine = ExplainabilityEngine(classifier)
    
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
        
        lr_exp = engine.explain_logistic_regression(sample)
        print(f"\n  Logistic Regression Explanation:")
        print(f"  {lr_exp['explanation_text']}")
        
        lime_exp = engine.explain_with_lime(sample)
        if 'error' not in lime_exp:
            print(f"\n  LIME Explanation:")
            print(f"  {lime_exp['explanation_text']}")
            print(f"\n  Top Contributing Features:")
            for feat in lime_exp['feature_weights'][:5]:
                print(f"    - {feat['feature']:30s} weight: {feat['weight']:+.4f}")

if __name__ == "__main__":
    main()
