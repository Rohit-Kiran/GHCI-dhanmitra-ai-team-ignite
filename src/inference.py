"""
DhanMitra AI - Inference Module
Real-time prediction and categorization of transactions.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.preprocess import clean_description
from src.model import TransactionClassifier
from config.settings import MODEL_DIR, CLASSIFIER_PATH, LABEL_ENCODER_PATH, EMBEDDINGS_CACHE_PATH


class InferenceEngine:
    """Inference engine for transaction categorization."""
    
    def __init__(self, model_dir: str = None):
        """
        Initialize inference engine.
        
        Args:
            model_dir: Directory containing model artifacts
        """
        self.model_dir = model_dir or str(MODEL_DIR)
        self.classifier = None
        self._load_model()
    
    def _load_model(self):
        """Load trained model artifacts."""
        print("📦 Loading trained model...")
        
        classifier_path = os.path.join(self.model_dir, 'classifier.pkl')
        label_encoder_path = os.path.join(self.model_dir, 'label_encoder.pkl')
        embeddings_cache_path = os.path.join(self.model_dir, 'embeddings_cache.pkl')
        
        # Check if model exists
        if not os.path.exists(classifier_path):
            raise FileNotFoundError(
                f"Model not found at {classifier_path}. "
                "Please train the model first using: python src/train.py"
            )
        
        # Load model
        self.classifier = TransactionClassifier(model_dir=self.model_dir)
        self.classifier.load(
            classifier_path=classifier_path,
            label_encoder_path=label_encoder_path,
            embeddings_cache_path=embeddings_cache_path
        )
        
        print("✅ Model loaded successfully\n")
    
    def predict_category(self, text: str) -> dict:
        """
        Predict category for a transaction description.
        
        Args:
            text: Raw transaction description
            
        Returns:
            Dictionary with prediction results:
            {
                "original_text": str,
                "clean_text": str,
                "predicted_category": str,
                "confidence": float,
                "all_probabilities": dict,
                "explanation": str
            }
        """
        # Step 1: Clean text
        clean_text = clean_description(text)
        
        if not clean_text:
            return {
                "original_text": text,
                "clean_text": "",
                "predicted_category": "Others",
                "confidence": 0.0,
                "all_probabilities": {},
                "explanation": "Invalid or empty transaction description"
            }
        
        # Step 2: Predict
        pred_label, confidence, all_probs = self.classifier.predict_single(clean_text)
        
        # Step 3: Generate explanation
        explanation = self._generate_explanation(clean_text, pred_label, confidence, all_probs)
        
        return {
            "original_text": text,
            "clean_text": clean_text,
            "predicted_category": pred_label,
            "confidence": float(confidence),
            "all_probabilities": all_probs,
            "explanation": explanation
        }
    
    def predict_batch(self, texts: list) -> list:
        """
        Predict categories for multiple transactions.
        
        Args:
            texts: List of transaction descriptions
            
        Returns:
            List of prediction dictionaries
        """
        return [self.predict_category(text) for text in texts]
    
    def _generate_explanation(self, clean_text: str, pred_label: str, 
                            confidence: float, all_probs: dict) -> str:
        """
        Generate human-readable explanation for prediction.
        
        Args:
            clean_text: Cleaned transaction description
            pred_label: Predicted category
            confidence: Prediction confidence
            all_probs: All class probabilities
            
        Returns:
            Explanation string
        """
        # Extract key tokens
        tokens = clean_text.split()
        
        # Get top 3 predictions
        top_3 = sorted(all_probs.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Build explanation
        explanation_parts = []
        
        # Main prediction
        if confidence > 0.8:
            explanation_parts.append(f"Highly confident this is '{pred_label}'")
        elif confidence > 0.6:
            explanation_parts.append(f"Likely categorized as '{pred_label}'")
        else:
            explanation_parts.append(f"Tentatively categorized as '{pred_label}'")
        
        # Key tokens
        if len(tokens) <= 5:
            key_tokens = tokens
        else:
            # Heuristic: middle tokens often contain merchant names
            key_tokens = tokens[:3]
        
        if key_tokens:
            keywords_str = ', '.join([f"'{t}'" for t in key_tokens])
            explanation_parts.append(
                f"based on keywords: {keywords_str}"
            )
        
        # Alternative categories
        if len(top_3) > 1:
            second_best = top_3[1]
            if second_best[1] > 0.2:  # If second best has >20% probability
                explanation_parts.append(
                    f"(could also be '{second_best[0]}' with {second_best[1]:.1%} confidence)"
                )
        
        return ". ".join(explanation_parts) + "."


def interactive_mode():
    """Run interactive prediction mode."""
    print("\n" + "=" * 80)
    print("DhanMitra AI - Interactive Transaction Categorization")
    print("=" * 80)
    print("\nType transaction descriptions to get predictions.")
    print("Type 'quit' or 'exit' to stop.\n")
    
    # Initialize engine
    try:
        engine = InferenceEngine()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        return
    
    while True:
        try:
            # Get user input
            text = input("\n📝 Enter transaction description: ").strip()
            
            if not text:
                continue
            
            if text.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            # Predict
            result = engine.predict_category(text)
            
            # Display results
            print("\n" + "-" * 80)
            print(f"Original:   {result['original_text']}")
            print(f"Cleaned:    {result['clean_text']}")
            print(f"Category:   {result['predicted_category']}")
            print(f"Confidence: {result['confidence']:.4f}")
            print(f"\nExplanation: {result['explanation']}")
            
            # Show top 3 predictions
            print(f"\nTop 3 Predictions:")
            top_3 = sorted(result['all_probabilities'].items(), 
                          key=lambda x: x[1], reverse=True)[:3]
            for i, (cat, prob) in enumerate(top_3, 1):
                bar = "█" * int(prob * 40)
                print(f"  {i}. {cat:20s} {prob:.4f} {bar}")
            
            print("-" * 80)
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


def batch_mode(input_file: str, output_file: str = None):
    """
    Run batch prediction from file.
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to output CSV file (optional)
    """
    import pandas as pd
    
    print(f"\n📂 Loading transactions from: {input_file}")
    
    # Load input
    df = pd.read_csv(input_file)
    
    # Detect text column
    text_col = None
    for col in df.columns:
        if 'description' in col.lower() or 'text' in col.lower():
            text_col = col
            break
    
    if text_col is None:
        text_col = df.columns[0]
    
    print(f"Using column: {text_col}")
    
    # Initialize engine
    engine = InferenceEngine()
    
    # Predict
    print(f"\n🤖 Predicting categories for {len(df)} transactions...")
    results = engine.predict_batch(df[text_col].tolist())
    
    # Add results to dataframe
    df['Predicted_Category'] = [r['predicted_category'] for r in results]
    df['Confidence'] = [r['confidence'] for r in results]
    df['Cleaned_Text'] = [r['clean_text'] for r in results]
    
    # Save output
    if output_file:
        df.to_csv(output_file, index=False)
        print(f"✅ Saved predictions to: {output_file}")
    else:
        print(f"\n📊 Prediction Results:")
        print(df[['Predicted_Category', 'Confidence']].head(10))


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='DhanMitra AI - Transaction Categorization')
    parser.add_argument('--mode', choices=['interactive', 'batch'], default='interactive',
                       help='Inference mode (default: interactive)')
    parser.add_argument('--input', type=str, help='Input CSV file for batch mode')
    parser.add_argument('--output', type=str, help='Output CSV file for batch mode')
    
    args = parser.parse_args()
    
    if args.mode == 'interactive':
        interactive_mode()
    elif args.mode == 'batch':
        if not args.input:
            print("❌ Error: --input required for batch mode")
            return
        batch_mode(args.input, args.output)


if __name__ == "__main__":
    main()
