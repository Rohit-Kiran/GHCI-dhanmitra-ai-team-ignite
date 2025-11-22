
import json
from pathlib import Path
from typing import Dict, Optional

CATEGORY_MAPPING = {
    'food_dining': 'Dining',
    
    'grocery_pos': 'Groceries',
    'grocery_net': 'Groceries',
    
    'shopping_pos': 'Shopping',
    'shopping_net': 'Shopping',
    'misc_pos': 'Shopping',
    'misc_net': 'Shopping',
    
    'gas_transport': 'Travel',
    'entertainment': 'Entertainment',
    
    'health_fitness': 'Healthcare',
    'personal_care': 'Healthcare',
    
    'home': 'Utilities',
    'kids_pets': 'Shopping',
    'travel': 'Travel',
}

MERCHANT_PATTERNS = {
    'Fuel': ['shell', 'iocl', 'hpcl', 'bpcl', 'petrol', 'diesel', 'fuel', 'gas station', 'bp', 'essar'],
    'Travel': ['uber', 'ola', 'rapido', 'metro', 'cab', 'taxi', 'bus', 'train', 'airline', 'airport'],
    'Groceries': ['dmart', 'bigbasket', 'grocery', 'supermarket', 'reliance fresh', 'more', 'spencer'],
    'Dining': ['starbucks', 'cafe', 'restaurant', 'zomato', 'swiggy', 'food', 'mcdonald', 'kfc', 'dominos'],
    'Utilities': ['electricity', 'water', 'gas bill', 'internet', 'broadband', 'mobile recharge', 'airtel', 'jio'],
}

def map_category(original_category: str, merchant_text: Optional[str] = None) -> str:
    original_category = original_category.lower().strip()
    
    if original_category in CATEGORY_MAPPING:
        mapped_category = CATEGORY_MAPPING[original_category]
        
        if original_category == 'gas_transport' and merchant_text:
            merchant_lower = merchant_text.lower()
            
            for pattern in MERCHANT_PATTERNS['Fuel']:
                if pattern in merchant_lower:
                    return 'Fuel'
            
            for pattern in MERCHANT_PATTERNS['Travel']:
                if pattern in merchant_lower:
                    return 'Travel'
            
            return 'Travel'
        
        return mapped_category
    
    return 'Others'

def get_all_real_world_categories() -> list:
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
    config_path = Path(__file__).parent.parent / 'config' / 'categories.json'
    
    if not config_path.exists():
        print(f"⚠️  Categories config not found: {config_path}")
        return {}
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    keywords_map = {}
    for category, details in config.get('categories', {}).items():
        keywords_map[category] = details.get('keywords', [])
    
    return keywords_map

def remap_dataset(texts: list, labels: list) -> tuple:
    remapped_labels = []
    
    for text, label in zip(texts, labels):
        remapped_label = map_category(label, text)
        remapped_labels.append(remapped_label)
    
    return texts, remapped_labels

def get_category_distribution(labels: list) -> dict:
    from collections import Counter
    return dict(Counter(labels))

if __name__ == "__main__":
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
