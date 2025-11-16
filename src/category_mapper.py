"""
DhanMitra AI - Category Mapping Module
Maps synthetic dataset categories to real-world spending categories.
"""

import json
from pathlib import Path
from typing import Dict, Optional


# Intelligent mapping from dataset categories to real-world categories
CATEGORY_MAPPING = {
    # Food & Dining
    'food_dining': 'Dining',
    
    # Groceries
    'grocery_pos': 'Groceries',
    'grocery_net': 'Groceries',
    
    # Shopping
    'shopping_pos': 'Shopping',
    'shopping_net': 'Shopping',
    'misc_pos': 'Shopping',  # Miscellaneous retail
    'misc_net': 'Shopping',  # Miscellaneous online
    
    # Travel & Transportation
    'gas_transport': 'Travel',  # Mixed: split into Fuel + Travel based on merchant
    
    # Entertainment
    'entertainment': 'Entertainment',
    
    # Personal Care & Health
    'health_fitness': 'Healthcare',
    'personal_care': 'Healthcare',
    
    # Home & Family
    'home': 'Utilities',  # Home improvement, utilities
    'kids_pets': 'Shopping',  # Kids & pets products
    
    # Travel
    'travel': 'Travel',
}


# Secondary refinement: use merchant name patterns for disambiguation
MERCHANT_PATTERNS = {
    'Fuel': ['shell', 'iocl', 'hpcl', 'bpcl', 'petrol', 'diesel', 'fuel', 'gas station', 'bp', 'essar'],
    'Travel': ['uber', 'ola', 'rapido', 'metro', 'cab', 'taxi', 'bus', 'train', 'airline', 'airport'],
    'Groceries': ['dmart', 'bigbasket', 'grocery', 'supermarket', 'reliance fresh', 'more', 'spencer'],
    'Dining': ['starbucks', 'cafe', 'restaurant', 'zomato', 'swiggy', 'food', 'mcdonald', 'kfc', 'dominos'],
    'Utilities': ['electricity', 'water', 'gas bill', 'internet', 'broadband', 'mobile recharge', 'airtel', 'jio'],
}


def map_category(original_category: str, merchant_text: Optional[str] = None) -> str:
    """
    Map synthetic dataset category to real-world category.
    Uses merchant text for disambiguation when needed.
    
    Args:
        original_category: Original dataset category (e.g., 'shopping_pos')
        merchant_text: Merchant description for disambiguation (optional)
        
    Returns:
        Real-world category (e.g., 'Shopping')
    """
    # Normalize category
    original_category = original_category.lower().strip()
    
    # Direct mapping
    if original_category in CATEGORY_MAPPING:
        mapped_category = CATEGORY_MAPPING[original_category]
        
        # Special case: gas_transport needs disambiguation
        if original_category == 'gas_transport' and merchant_text:
            merchant_lower = merchant_text.lower()
            
            # Check for fuel patterns
            for pattern in MERCHANT_PATTERNS['Fuel']:
                if pattern in merchant_lower:
                    return 'Fuel'
            
            # Check for travel patterns
            for pattern in MERCHANT_PATTERNS['Travel']:
                if pattern in merchant_lower:
                    return 'Travel'
            
            # Default to Travel if ambiguous
            return 'Travel'
        
        return mapped_category
    
    # Fallback: try to match with real-world categories
    return 'Others'


def get_all_real_world_categories() -> list:
    """Get list of all real-world categories."""
    return [
        'Dining',
        'Groceries', 
        'Fuel',
        'Travel',
        'Shopping',
        'Entertainment',
        'Utilities',
        'Healthcare',
        'Education',
        'Insurance',
        'Investment',
        'Transfer',
        'Others'
    ]


def load_category_keywords() -> Dict[str, list]:
    """Load category keywords from categories.json."""
    config_path = Path(__file__).parent.parent / 'config' / 'categories.json'
    
    if not config_path.exists():
        print(f"⚠️  Categories config not found: {config_path}")
        return {}
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    # Extract keywords for each category
    keywords_map = {}
    for category, details in config.get('categories', {}).items():
        keywords_map[category] = details.get('keywords', [])
    
    return keywords_map


def remap_dataset(texts: list, labels: list) -> tuple:
    """
    Remap entire dataset from synthetic to real-world categories.
    
    Args:
        texts: List of transaction descriptions
        labels: List of original synthetic categories
        
    Returns:
        Tuple of (texts, remapped_labels)
    """
    remapped_labels = []
    
    for text, label in zip(texts, labels):
        remapped_label = map_category(label, text)
        remapped_labels.append(remapped_label)
    
    return texts, remapped_labels


def get_category_distribution(labels: list) -> dict:
    """Get distribution of categories in dataset."""
    from collections import Counter
    return dict(Counter(labels))


if __name__ == "__main__":
    # Test category mapping
    print("Testing Category Mapper:\n")
    print("=" * 80)
    
    test_cases = [
        ("shopping_pos", "amazon online shopping"),
        ("grocery_pos", "dmart groceries"),
        ("gas_transport", "shell petrol station"),
        ("gas_transport", "uber ride to airport"),
        ("food_dining", "starbucks coffee"),
        ("entertainment", "netflix subscription"),
        ("health_fitness", "apollo pharmacy"),
    ]
    
    print("\n📊 Category Mapping Examples:\n")
    for original, merchant in test_cases:
        mapped = map_category(original, merchant)
        print(f"  {original:20s} + '{merchant}' → {mapped}")
    
    print("\n" + "=" * 80)
    print(f"\n✅ Real-world categories: {', '.join(get_all_real_world_categories())}")
