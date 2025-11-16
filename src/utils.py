"""
DhanMitra AI - Utility Functions
Helper functions for data loading, visualization, and reporting.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Optional
from pathlib import Path


def load_dataset(file_path: str, 
                 text_column: str = None,
                 label_column: str = None) -> pd.DataFrame:
    """
    Load transaction dataset from CSV.
    Auto-detects column names if not specified.
    
    Args:
        file_path: Path to CSV file
        text_column: Name of column containing transaction descriptions (auto-detected if None)
        label_column: Name of column containing categories (auto-detected if None)
        
    Returns:
        Pandas DataFrame
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dataset not found: {file_path}")
    
    print(f"📂 Loading dataset from: {file_path}")
    df = pd.read_csv(file_path)
    
    print(f"✅ Loaded {len(df)} transactions")
    print(f"Columns: {', '.join(df.columns.tolist())}")
    
    return df


def save_dataset(df: pd.DataFrame, file_path: str):
    """
    Save DataFrame to CSV.
    
    Args:
        df: Pandas DataFrame
        file_path: Output CSV path
    """
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    df.to_csv(file_path, index=False)
    print(f"✅ Saved dataset to: {file_path}")


def plot_confusion_matrix(cm: np.ndarray, 
                         class_names: List[str],
                         output_path: Optional[str] = None,
                         figsize: tuple = (10, 8)):
    """
    Plot confusion matrix heatmap.
    
    Args:
        cm: Confusion matrix
        class_names: List of class names
        output_path: Path to save figure (optional)
        figsize: Figure size
    """
    plt.figure(figsize=figsize)
    
    # Normalize confusion matrix
    cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
    
    # Create heatmap
    sns.heatmap(cm_normalized, 
                annot=True, 
                fmt='.2f',
                cmap='Blues',
                xticklabels=class_names,
                yticklabels=class_names,
                cbar_kws={'label': 'Proportion'})
    
    plt.title('Confusion Matrix (Normalized)', fontsize=14, fontweight='bold')
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved confusion matrix to: {output_path}")
    else:
        plt.show()
    
    plt.close()


def plot_category_distribution(labels: List[str],
                               title: str = 'Category Distribution',
                               output_path: Optional[str] = None,
                               figsize: tuple = (12, 6)):
    """
    Plot distribution of categories.
    
    Args:
        labels: List of category labels
        title: Plot title
        output_path: Path to save figure (optional)
        figsize: Figure size
    """
    from collections import Counter
    
    # Count categories
    category_counts = Counter(labels)
    categories = list(category_counts.keys())
    counts = list(category_counts.values())
    
    # Create bar plot
    plt.figure(figsize=figsize)
    bars = plt.bar(range(len(categories)), counts, color='steelblue', alpha=0.8)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=10)
    
    plt.xlabel('Category', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.xticks(range(len(categories)), categories, rotation=45, ha='right')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved category distribution to: {output_path}")
    else:
        plt.show()
    
    plt.close()


def save_classification_report(report_dict: dict,
                               output_path: str):
    """
    Save classification report to text file.
    
    Args:
        report_dict: Classification report dictionary
        output_path: Output file path
    """
    with open(output_path, 'w') as f:
        f.write("Classification Report\n")
        f.write("=" * 80 + "\n\n")
        
        # Write per-class metrics
        for label, metrics in report_dict.items():
            if label in ['accuracy', 'macro avg', 'weighted avg']:
                continue
            
            f.write(f"Class: {label}\n")
            f.write(f"  Precision: {metrics.get('precision', 0):.4f}\n")
            f.write(f"  Recall:    {metrics.get('recall', 0):.4f}\n")
            f.write(f"  F1-Score:  {metrics.get('f1-score', 0):.4f}\n")
            f.write(f"  Support:   {metrics.get('support', 0)}\n")
            f.write("\n")
        
        # Write aggregate metrics
        f.write("-" * 80 + "\n")
        f.write(f"Accuracy: {report_dict.get('accuracy', 0):.4f}\n\n")
        
        if 'macro avg' in report_dict:
            f.write("Macro Average:\n")
            f.write(f"  Precision: {report_dict['macro avg'].get('precision', 0):.4f}\n")
            f.write(f"  Recall:    {report_dict['macro avg'].get('recall', 0):.4f}\n")
            f.write(f"  F1-Score:  {report_dict['macro avg'].get('f1-score', 0):.4f}\n\n")
        
        if 'weighted avg' in report_dict:
            f.write("Weighted Average:\n")
            f.write(f"  Precision: {report_dict['weighted avg'].get('precision', 0):.4f}\n")
            f.write(f"  Recall:    {report_dict['weighted avg'].get('recall', 0):.4f}\n")
            f.write(f"  F1-Score:  {report_dict['weighted avg'].get('f1-score', 0):.4f}\n")
        
        f.write("=" * 80 + "\n")
    
    print(f"✅ Saved classification report to: {output_path}")


def print_training_summary(metrics: dict):
    """
    Print formatted training summary.
    
    Args:
        metrics: Dictionary of training metrics
    """
    print("\n" + "=" * 80)
    print("TRAINING SUMMARY")
    print("=" * 80)
    
    print(f"\n📊 Overall Performance:")
    print(f"  Training Accuracy:   {metrics.get('train_accuracy', 0):.4f}")
    print(f"  Test Accuracy:       {metrics.get('test_accuracy', 0):.4f}")
    print(f"  Weighted F1 Score:   {metrics.get('f1_score', 0):.4f}")
    
    if 'classification_report' in metrics:
        report = metrics['classification_report']
        
        print(f"\n🎯 Per-Class F1 Scores:")
        for label, values in report.items():
            if label not in ['accuracy', 'macro avg', 'weighted avg']:
                f1 = values.get('f1-score', 0)
                support = values.get('support', 0)
                print(f"  {label:20s} F1: {f1:.4f}  (n={support})")
    
    print("\n" + "=" * 80)


def ensure_dir(directory: str):
    """
    Ensure directory exists, create if not.
    
    Args:
        directory: Directory path
    """
    Path(directory).mkdir(parents=True, exist_ok=True)


def get_dataset_info(df: pd.DataFrame, 
                     text_column: str = 'Description',
                     label_column: str = 'Category') -> dict:
    """
    Get summary information about dataset.
    
    Args:
        df: Pandas DataFrame
        text_column: Name of text column
        label_column: Name of label column
        
    Returns:
        Dictionary with dataset statistics
    """
    info = {
        'total_samples': len(df),
        'columns': df.columns.tolist(),
        'missing_values': df.isnull().sum().to_dict(),
    }
    
    if text_column in df.columns:
        info['avg_text_length'] = df[text_column].astype(str).str.len().mean()
        info['avg_word_count'] = df[text_column].astype(str).str.split().str.len().mean()
    
    if label_column in df.columns:
        info['num_categories'] = df[label_column].nunique()
        info['category_distribution'] = df[label_column].value_counts().to_dict()
        info['class_balance'] = df[label_column].value_counts(normalize=True).to_dict()
    
    return info


if __name__ == "__main__":
    # Test utilities
    print("Testing Utility Functions\n")
    print("=" * 80)
    
    # Test dataset info
    sample_df = pd.DataFrame({
        'Description': ['Starbucks Coffee', 'Amazon Shopping', 'Uber Ride'],
        'Category': ['Dining', 'Shopping', 'Travel'],
        'Amount': [250, 1500, 180]
    })
    
    info = get_dataset_info(sample_df)
    print("\nDataset Info:")
    for key, value in info.items():
        print(f"  {key}: {value}")
