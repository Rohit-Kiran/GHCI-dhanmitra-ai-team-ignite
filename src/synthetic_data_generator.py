"""
DhanMitra AI - Synthetic Real-World Data Generator
Generates realistic merchant transaction examples for training.
"""

import random
import json
from pathlib import Path
from typing import List, Tuple


def load_categories_config() -> dict:
    """Load categories configuration from JSON."""
    config_path = Path(__file__).parent.parent / 'config' / 'categories.json'
    
    with open(config_path, 'r') as f:
        return json.load(f)


# Transaction context templates
TRANSACTION_TEMPLATES = [
    "{merchant}",
    "{merchant} payment",
    "{merchant} purchase",
    "{merchant} transaction",
    "payment to {merchant}",
    "pos purchase {merchant}",
    "online {merchant}",
    "{merchant} card payment",
    "{merchant} upi payment",
    "gpay {merchant}",
    "phonepe {merchant}",
    "paytm {merchant}",
]

# Additional merchant variations
MERCHANT_VARIATIONS = {
    'starbucks': ['Starbucks', 'STARBUCKS', 'Starbucks Coffee', 'Starbucks Cafe'],
    'zomato': ['Zomato', 'ZOMATO', 'Zomato Food Delivery', 'Zomato Order'],
    'swiggy': ['Swiggy', 'SWIGGY', 'Swiggy Food', 'Swiggy Delivery'],
    'amazon': ['Amazon', 'AMAZON', 'Amazon India', 'Amazon.in', 'AMZN'],
    'flipkart': ['Flipkart', 'FLIPKART', 'Flipkart Online', 'FLPKRT'],
    'uber': ['Uber', 'UBER', 'Uber India', 'Uber Trip'],
    'ola': ['Ola', 'OLA', 'Ola Cabs', 'OLA RIDE'],
    'dmart': ['DMart', 'DMART', 'D-Mart', 'Avenue Supermarts'],
    'bigbasket': ['BigBasket', 'BIGBASKET', 'Big Basket', 'BIGBSKT'],
    'iocl': ['IOCL', 'Indian Oil', 'IndianOil', 'IOC'],
    'netflix': ['Netflix', 'NETFLIX', 'Netflix India'],
    'airtel': ['Airtel', 'AIRTEL', 'Bharti Airtel'],
}


def generate_merchant_variations(keyword: str) -> List[str]:
    """Generate variations of a merchant keyword."""
    if keyword.lower() in MERCHANT_VARIATIONS:
        return MERCHANT_VARIATIONS[keyword.lower()]
    
    # Generate basic variations
    return [
        keyword,
        keyword.upper(),
        keyword.title(),
        keyword.lower(),
    ]


def generate_synthetic_examples(num_samples: int = 5000, 
                                augmentation_factor: int = 2) -> Tuple[List[str], List[str]]:
    """
    Generate synthetic real-world merchant transaction examples.
    
    Args:
        num_samples: Base number of samples to generate
        augmentation_factor: Number of variations per merchant
        
    Returns:
        Tuple of (texts, labels)
    """
    config = load_categories_config()
    categories = config.get('categories', {})
    
    synthetic_texts = []
    synthetic_labels = []
    
    # Calculate samples per category
    samples_per_category = num_samples // len(categories)
    
    print(f"\n🔧 Generating {num_samples} synthetic real-world merchant examples...")
    print(f"   Samples per category: ~{samples_per_category}")
    
    for category, details in categories.items():
        keywords = details.get('keywords', [])
        
        if not keywords:
            continue
        
        category_samples = 0
        target_samples = samples_per_category * augmentation_factor
        
        # Generate samples for this category
        while category_samples < target_samples:
            # Select random keyword
            keyword = random.choice(keywords)
            
            # Generate variations
            merchant_variations = generate_merchant_variations(keyword)
            
            for merchant in merchant_variations:
                if category_samples >= target_samples:
                    break
                
                # Apply random template
                template = random.choice(TRANSACTION_TEMPLATES)
                text = template.format(merchant=merchant)
                
                synthetic_texts.append(text)
                synthetic_labels.append(category)
                category_samples += 1
    
    print(f"✅ Generated {len(synthetic_texts)} synthetic examples")
    print(f"   Augmentation ratio: {len(synthetic_texts) / num_samples:.2f}x")
    
    return synthetic_texts, synthetic_labels


def get_category_distribution(labels: List[str]) -> dict:
    """Get distribution of categories."""
    from collections import Counter
    return dict(Counter(labels))


if __name__ == "__main__":
    # Test synthetic data generation
    print("Testing Synthetic Data Generator:\n")
    print("=" * 80)
    
    texts, labels = generate_synthetic_examples(num_samples=100, augmentation_factor=2)
    
    print("\n📊 Sample Generated Examples:\n")
    for i in range(min(20, len(texts))):
        print(f"  {i+1:2d}. [{labels[i]:15s}] {texts[i]}")
    
    print("\n📊 Category Distribution:\n")
    dist = get_category_distribution(labels)
    for cat, count in sorted(dist.items(), key=lambda x: x[1], reverse=True):
        print(f"  {cat:15s} {count:4d} samples")
    
    print("\n" + "=" * 80)
