
import os
import sys
from pathlib import Path
from datetime import datetime
import pandas as pd
from typing import Optional, List

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.preprocess import clean_description
from src.model import TransactionClassifier
from config.settings import FEEDBACK_PATH, MODEL_DIR

class FeedbackManager:
    
    def __init__(self, feedback_path: str = None, model_dir: str = None):
        self.feedback_path = feedback_path or str(FEEDBACK_PATH)
        self.model_dir = model_dir or str(MODEL_DIR)
        
        os.makedirs(os.path.dirname(self.feedback_path), exist_ok=True)
        
        if not os.path.exists(self.feedback_path):
            self._initialize_feedback_file()
    
    def _initialize_feedback_file(self):
        df = pd.DataFrame(columns=[
            'timestamp',
            'original_text',
            'cleaned_text',
            'predicted_category',
            'correct_category',
            'confidence',
            'user_id',
            'notes'
        ])
        df.to_csv(self.feedback_path, index=False)
        print(f"✅ Initialized feedback file: {self.feedback_path}")
    
    def store_feedback(self, 
                      text: str,
                      predicted_category: str,
                      correct_category: str,
                      confidence: float = None,
                      user_id: str = None,
                      notes: str = None):
        cleaned_text = clean_description(text)
        
        feedback_entry = {
            'timestamp': datetime.now().isoformat(),
            'original_text': text,
            'cleaned_text': cleaned_text,
            'predicted_category': predicted_category,
            'correct_category': correct_category,
            'confidence': confidence or 0.0,
            'user_id': user_id or 'anonymous',
            'notes': notes or ''
        }
        
        if os.path.exists(self.feedback_path) and os.path.getsize(self.feedback_path) > 0:
            df = pd.read_csv(self.feedback_path)
        else:
            df = pd.DataFrame()
        
        df = pd.concat([df, pd.DataFrame([feedback_entry])], ignore_index=True)
        
        df.to_csv(self.feedback_path, index=False)
        
        print(f"✅ Stored feedback: '{text}' → {correct_category}")
        
        return feedback_entry
    
    def get_feedback_stats(self) -> dict:
        if not os.path.exists(self.feedback_path) or os.path.getsize(self.feedback_path) == 0:
            return {
                'total_feedback': 0,
                'correction_rate': 0.0,
                'category_corrections': {}
            }
        
        df = pd.read_csv(self.feedback_path)
        
        total_feedback = len(df)
        
        corrections = df[df['predicted_category'] != df['correct_category']]
        correction_rate = len(corrections) / total_feedback if total_feedback > 0 else 0.0
        
        category_corrections = {}
        for category in df['predicted_category'].unique():
            cat_df = df[df['predicted_category'] == category]
            cat_corrections = cat_df[cat_df['predicted_category'] != cat_df['correct_category']]
            category_corrections[category] = {
                'total': len(cat_df),
                'corrections': len(cat_corrections),
                'accuracy': 1.0 - (len(cat_corrections) / len(cat_df)) if len(cat_df) > 0 else 0.0
            }
        
        return {
            'total_feedback': total_feedback,
            'total_corrections': len(corrections),
            'correction_rate': correction_rate,
            'category_corrections': category_corrections,
            'unique_users': df['user_id'].nunique(),
            'date_range': {
                'first': df['timestamp'].min(),
                'last': df['timestamp'].max()
            }
        }
    
    def get_feedback_data(self, limit: Optional[int] = None) -> pd.DataFrame:
        if not os.path.exists(self.feedback_path) or os.path.getsize(self.feedback_path) == 0:
            return pd.DataFrame()
        
        df = pd.read_csv(self.feedback_path)
        
        if limit:
            df = df.tail(limit)
        
        return df
    
    def retrain_with_feedback(self, 
                             original_dataset_path: str,
                             min_feedback_samples: int = 10,
                             feedback_weight: float = 2.0):
        print("\n" + "=" * 80)
        print("DhanMitra AI - Retraining with Feedback")
        print("=" * 80)
        
        feedback_df = self.get_feedback_data()
        
        if len(feedback_df) < min_feedback_samples:
            print(f"⚠️  Not enough feedback samples for retraining.")
            print(f"   Current: {len(feedback_df)}, Required: {min_feedback_samples}")
            return
        
        print(f"\n📊 Feedback Statistics:")
        stats = self.get_feedback_stats()
        print(f"  Total feedback:    {stats['total_feedback']}")
        print(f"  Total corrections: {stats['total_corrections']}")
        print(f"  Correction rate:   {stats['correction_rate']:.2%}")
        
        print(f"\n📂 Loading original dataset from: {original_dataset_path}")
        original_df = pd.read_csv(original_dataset_path)
        
        text_col = None
        label_col = None
        
        for col in original_df.columns:
            col_lower = col.lower()
            if 'description' in col_lower or 'text' in col_lower:
                text_col = col
            if 'category' in col_lower or 'label' in col_lower:
                label_col = col
        
        if not text_col or not label_col:
            print("❌ Error: Could not detect text/label columns in original dataset")
            return
        
        feedback_texts = feedback_df['cleaned_text'].tolist()
        feedback_labels = feedback_df['correct_category'].tolist()
        
        weighted_feedback_texts = feedback_texts * int(feedback_weight)
        weighted_feedback_labels = feedback_labels * int(feedback_weight)
        
        original_texts = original_df[text_col].astype(str).tolist()
        original_labels = original_df[label_col].astype(str).tolist()
        
        original_texts_cleaned = [clean_description(t) for t in original_texts]
        
        all_texts = original_texts_cleaned + weighted_feedback_texts
        all_labels = original_labels + weighted_feedback_labels
        
        valid_indices = [i for i, text in enumerate(all_texts) if text.strip()]
        all_texts = [all_texts[i] for i in valid_indices]
        all_labels = [all_labels[i] for i in valid_indices]
        
        print(f"\n📊 Combined Dataset:")
        print(f"  Original samples:  {len(original_texts_cleaned)}")
        print(f"  Feedback samples:  {len(weighted_feedback_texts)}")
        print(f"  Total samples:     {len(all_texts)}")
        
        print("\n🤖 Retraining model with feedback...")
        classifier = TransactionClassifier(model_dir=self.model_dir)
        
        metrics = classifier.train(
            texts=all_texts,
            labels=all_labels,
            test_size=0.2,
            random_state=42
        )
        
        print("\n💾 Saving updated model...")
        classifier.save()
        
        print("\n✅ Retraining complete!")
        print(f"   New test accuracy: {metrics['test_accuracy']:.4f}")
        print(f"   New F1 score:      {metrics['f1_score']:.4f}")
        
        archive_path = self.feedback_path.replace('.csv', f'_archived_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
        feedback_df.to_csv(archive_path, index=False)
        print(f"\n📦 Archived feedback to: {archive_path}")
        
        self._initialize_feedback_file()
        print(f"✅ Reset feedback file for new corrections")
        
        return metrics

def interactive_feedback():
    print("\n" + "=" * 80)
    print("DhanMitra AI - Interactive Feedback Collection")
    print("=" * 80)
    print("\nProvide corrections for misclassified transactions.")
    print("Type 'quit' to exit, 'stats' to see statistics.\n")
    
    manager = FeedbackManager()
    
    from src.inference import InferenceEngine
    
    try:
        engine = InferenceEngine()
    except FileNotFoundError:
        print("❌ Model not found. Please train first: python src/train.py")
        return
    
    while True:
        try:
            command = input("\n📝 Command [predict/stats/retrain/quit]: ").strip().lower()
            
            if command in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            elif command == 'stats':
                stats = manager.get_feedback_stats()
                print("\n📊 Feedback Statistics:")
                print(f"  Total feedback:    {stats['total_feedback']}")
                print(f"  Total corrections: {stats['total_corrections']}")
                print(f"  Correction rate:   {stats['correction_rate']:.2%}")
            
            elif command == 'retrain':
                dataset_path = input("Enter original dataset path: ").strip()
                if os.path.exists(dataset_path):
                    manager.retrain_with_feedback(dataset_path)
                else:
                    print(f"❌ File not found: {dataset_path}")
            
            elif command == 'predict':
                text = input("Enter transaction description: ").strip()
                
                if not text:
                    continue
                
                result = engine.predict_category(text)
                
                print(f"\nPredicted: {result['predicted_category']} (confidence: {result['confidence']:.4f})")
                
                is_correct = input("Is this correct? (y/n): ").strip().lower()
                
                if is_correct == 'n':
                    correct_category = input("Enter correct category: ").strip()
                    
                    manager.store_feedback(
                        text=text,
                        predicted_category=result['predicted_category'],
                        correct_category=correct_category,
                        confidence=result['confidence']
                    )
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='DhanMitra AI - Feedback Management')
    parser.add_argument('--interactive', action='store_true',
                       help='Run interactive feedback collection')
    parser.add_argument('--stats', action='store_true',
                       help='Show feedback statistics')
    parser.add_argument('--retrain', type=str,
                       help='Retrain model with feedback (provide original dataset path)')
    
    args = parser.parse_args()
    
    manager = FeedbackManager()
    
    if args.interactive:
        interactive_feedback()
    elif args.stats:
        stats = manager.get_feedback_stats()
        print("\n📊 Feedback Statistics:")
        print(f"  Total feedback:    {stats['total_feedback']}")
        print(f"  Total corrections: {stats['total_corrections']}")
        print(f"  Correction rate:   {stats['correction_rate']:.2%}")
    elif args.retrain:
        manager.retrain_with_feedback(args.retrain)
    else:
        print("Use --interactive, --stats, or --retrain")

if __name__ == "__main__":
    main()
