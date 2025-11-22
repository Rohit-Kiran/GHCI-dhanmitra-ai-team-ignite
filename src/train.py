
import os
import sys
import warnings
warnings.filterwarnings('ignore')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
from pathlib import Path

from src.preprocess import clean_description
from src.augment import augment_dataset
from src.model import TransactionClassifier
from src.category_mapper import remap_dataset, get_category_distribution
from src.synthetic_data_generator import generate_synthetic_examples
from src.utils import (
    load_dataset, 
    plot_confusion_matrix,
    plot_category_distribution,
    save_classification_report,
    print_training_summary,
    get_dataset_info
)

import sys
sys.path.append(str(Path(__file__).parent.parent / 'config'))
from settings import (
    DATASET_PATH,
    MODEL_DIR,
    TEST_SIZE,
    RANDOM_STATE,
    AUGMENTATION_FACTOR,
    CLASSIFIER_PATH,
    LABEL_ENCODER_PATH,
    EMBEDDINGS_CACHE_PATH,
    CLASSIFIER_TYPE
)

def main(sample_size=None):
    
    print("\n" + "=" * 80)
    print("DhanMitra AI - Transaction Categorization Training")
    print("=" * 80)
    
    print("\n📂 Step 1: Loading Dataset")
    print("-" * 80)
    
    if not DATASET_PATH.exists():
        print(f"❌ Error: Dataset not found at {DATASET_PATH}")
        print("Please ensure credit_card_transactions.csv is in data/raw/")
        return
    
    df = load_dataset(str(DATASET_PATH))
    
    if sample_size and len(df) > sample_size:
        print(f"\n⚠️  Sampling {sample_size} transactions from {len(df)} for faster training...")
        
        label_col_temp = None
        for col in df.columns:
            if 'category' in col.lower() or 'label' in col.lower():
                label_col_temp = col
                break
        
        if label_col_temp:
            min_samples_per_category = 150
            
            category_counts = df[label_col_temp].value_counts()
            
            sampled_dfs = []
            for category in category_counts.index:
                category_df = df[df[label_col_temp] == category]
                
                if len(category_df) < min_samples_per_category:
                    sampled_dfs.append(category_df)
                else:
                    n_samples = max(
                        min_samples_per_category,
                        int((len(category_df) / len(df)) * sample_size)
                    )
                    n_samples = min(n_samples, len(category_df))
                    sampled_dfs.append(category_df.sample(n=n_samples, random_state=42))
            
            df = pd.concat(sampled_dfs, ignore_index=True).sample(frac=1, random_state=42)
            print(f"✅ Using {len(df)} stratified sampled transactions")
            print(f"   Ensured minimum {min_samples_per_category} samples per category")
        else:
            df = df.sample(n=sample_size, random_state=42)
            print(f"✅ Using {len(df)} sampled transactions")
    
    print("\n📊 Dataset Statistics:")
    info = get_dataset_info(df)
    print(f"  Total Samples:       {info['total_samples']}")
    print(f"  Number of Categories: {info.get('num_categories', 'N/A')}")
    
    if 'category_distribution' in info:
        print(f"\n  Category Distribution:")
        for cat, count in sorted(info['category_distribution'].items(), 
                                key=lambda x: x[1], reverse=True):
            percentage = (count / info['total_samples']) * 100
            print(f"    {cat:20s} {count:5d} ({percentage:5.2f}%)")
    
    text_col = None
    label_col = None
    
    for col in df.columns:
        col_lower = col.lower()
        if 'description' in col_lower or 'text' in col_lower or 'merchant' in col_lower:
            text_col = col
        if 'category' in col_lower or 'label' in col_lower or 'type' in col_lower:
            label_col = col
    
    if text_col is None:
        print("❌ Error: Could not find text/description column")
        print(f"Available columns: {df.columns.tolist()}")
        return
    
    if label_col is None:
        print("❌ Error: Could not find category/label column")
        print(f"Available columns: {df.columns.tolist()}")
        return
    
    print(f"\n✅ Using columns:")
    print(f"  Text column:  {text_col}")
    print(f"  Label column: {label_col}")
    
    texts = df[text_col].astype(str).tolist()
    labels = df[label_col].astype(str).tolist()
    
    print("\n🧹 Step 2: Preprocessing Text")
    print("-" * 80)
    
    print("Cleaning transaction descriptions...")
    cleaned_texts = [clean_description(text) for text in texts]
    
    valid_indices = [i for i, text in enumerate(cleaned_texts) if text.strip()]
    cleaned_texts = [cleaned_texts[i] for i in valid_indices]
    labels = [labels[i] for i in valid_indices]
    
    print(f"✅ Cleaned {len(cleaned_texts)} valid transactions")
    print(f"   Removed {len(texts) - len(cleaned_texts)} invalid/empty transactions")
    
    print("\n📝 Sample Cleaned Transactions (Before Remapping):")
    for i in range(min(5, len(cleaned_texts))):
        print(f"  {i+1}. [{labels[i]:15s}] {cleaned_texts[i][:60]}...")
    
    print("\n🗺️  Step 2.5: Remapping to Real-World Categories")
    print("-" * 80)
    
    print("Mapping synthetic dataset categories to real-world categories...")
    cleaned_texts, labels = remap_dataset(cleaned_texts, labels)
    
    remapped_dist = get_category_distribution(labels)
    print(f"\n✅ Remapped to {len(remapped_dist)} real-world categories:")
    for cat, count in sorted(remapped_dist.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / len(labels)) * 100
        print(f"   {cat:15s} {count:5d} ({percentage:5.2f}%)")
    
    print("\n📝 Sample After Remapping:")
    for i in range(min(5, len(cleaned_texts))):
        print(f"  {i+1}. [{labels[i]:15s}] {cleaned_texts[i][:60]}...")
    
    print("\n🏪 Step 3: Generating Synthetic Real-World Merchant Data")
    print("-" * 80)
    
    num_synthetic = min(10000, int(len(cleaned_texts) * 0.3))
    synthetic_texts, synthetic_labels = generate_synthetic_examples(
        num_samples=num_synthetic,
        augmentation_factor=2
    )
    
    print("\nCleaning synthetic merchant examples...")
    synthetic_texts = [clean_description(text) for text in synthetic_texts]
    
    print(f"\n📝 Sample Synthetic Examples:")
    for i in range(min(5, len(synthetic_texts))):
        print(f"  {i+1}. [{synthetic_labels[i]:15s}] {synthetic_texts[i][:60]}...")
    
    print("\n🔗 Step 4: Combining Real Dataset + Synthetic Data")
    print("-" * 80)
    
    combined_texts = cleaned_texts + synthetic_texts
    combined_labels = labels + synthetic_labels
    
    print(f"✅ Combined dataset:")
    print(f"   Original dataset:  {len(cleaned_texts):,} samples")
    print(f"   Synthetic data:    {len(synthetic_texts):,} samples")
    print(f"   Combined total:    {len(combined_texts):,} samples")
    print(f"   Synthetic ratio:   {len(synthetic_texts) / len(combined_texts) * 100:.1f}%")
    
    combined_dist = get_category_distribution(combined_labels)
    print(f"\n📊 Combined Category Distribution:")
    for cat, count in sorted(combined_dist.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / len(combined_labels)) * 100
        print(f"   {cat:15s} {count:6d} ({percentage:5.2f}%)")
    
    print("\n🔄 Step 5: Data Augmentation on Combined Dataset")
    print("-" * 80)
    
    print(f"Augmenting combined dataset with factor={AUGMENTATION_FACTOR}...")
    augmented_texts, augmented_labels = augment_dataset(
        combined_texts, 
        combined_labels, 
        augmentation_factor=AUGMENTATION_FACTOR
    )
    
    print(f"✅ Augmented dataset:")
    print(f"   Original samples:  {len(combined_texts):,}")
    print(f"   Augmented samples: {len(augmented_texts):,}")
    print(f"   Augmentation ratio: {len(augmented_texts) / len(combined_texts):.2f}x")
    
    plot_category_distribution(
        augmented_labels, 
        output_path=str(MODEL_DIR / 'category_distribution.png')
    )
    
    print("\n🤖 Step 6: Training Model on Augmented Combined Dataset")
    print("-" * 80)
    
    classifier = TransactionClassifier(
        model_dir=str(MODEL_DIR),
        classifier_type=CLASSIFIER_TYPE
    )
    
    metrics = classifier.train(
        texts=augmented_texts,
        labels=augmented_labels,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE
    )
    
    print("\n📈 Step 5: Generating Visualizations")
    print("-" * 80)
    
    plot_confusion_matrix(
        cm=metrics['confusion_matrix'],
        class_names=classifier.label_encoder.classes_,
        output_path=str(MODEL_DIR / 'confusion_matrix.png')
    )
    
    save_classification_report(
        report_dict=metrics['classification_report'],
        output_path=str(MODEL_DIR / 'classification_report.txt')
    )
    
    print("\n💾 Step 8: Saving Model Artifacts")
    print("-" * 80)
    
    classifier.save(
        classifier_path=str(CLASSIFIER_PATH),
        label_encoder_path=str(LABEL_ENCODER_PATH),
        embeddings_cache_path=str(EMBEDDINGS_CACHE_PATH)
    )
    
    print("\n🧪 Step 9: Testing Real-World Merchant Predictions")
    print("-" * 80)
    
    test_samples = [
        "Starbucks Coffee Shop Payment",
        "Amazon Online Shopping",
        "Uber Ride to Airport",
        "Zomato Food Delivery",
        "DMart Grocery Shopping",
        "IOCL Petrol Station",
        "Netflix Subscription",
        "Electricity Bill Payment",
    ]
    
    print("\n📝 Sample Predictions:")
    for sample in test_samples:
        cleaned = clean_description(sample)
        pred_label, confidence, all_probs = classifier.predict_single(cleaned)
        
        print(f"\n  Input:      {sample}")
        print(f"  Cleaned:    {cleaned}")
        print(f"  Predicted:  {pred_label} (confidence: {confidence:.4f})")
        
        top_3 = sorted(all_probs.items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"  Top 3:      " + ", ".join([f"{cat} ({prob:.3f})" for cat, prob in top_3]))
    
    print("\n" + "=" * 80)
    print("TRAINING COMPLETE! 🎉")
    print("=" * 80)
    
    print_training_summary(metrics)
    
    print("\n📁 Generated Files:")
    print(f"  Model:                {CLASSIFIER_PATH}")
    print(f"  Label Encoder:        {LABEL_ENCODER_PATH}")
    print(f"  Embeddings Cache:     {EMBEDDINGS_CACHE_PATH}")
    print(f"  Confusion Matrix:     {MODEL_DIR / 'confusion_matrix.png'}")
    print(f"  Category Distribution: {MODEL_DIR / 'category_distribution.png'}")
    print(f"  Classification Report: {MODEL_DIR / 'classification_report.txt'}")
    
    print("\n🚀 Next Steps:")
    print("  1. Review the confusion matrix and classification report")
    print("  2. Test inference with: python src/inference.py")
    print("  3. Add feedback data to improve the model")
    print("  4. Deploy the model using Flask API")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train DhanMitra AI model')
    parser.add_argument('--sample', type=int, default=100000,
                       help='Number of samples to use (default: 100000 for balance of speed and accuracy)')
    parser.add_argument('--full', action='store_true',
                       help='Use full dataset (overrides --sample)')
    
    args = parser.parse_args()
    
    sample_size = None if args.full else args.sample
    
    try:
        main(sample_size=sample_size)
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
