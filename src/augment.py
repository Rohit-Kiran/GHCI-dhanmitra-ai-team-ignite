"""
DhanMitra AI - Data Augmentation Module
Generates synthetic variations of transaction descriptions for robust training.
"""

import random
import re
from typing import List


# Hindi/Devanagari transliteration mapping (enhanced)
TRANSLITERATION_MAP = {
    'payment': 'पेमेंट',
    'delivery': 'डिलीवरी',
    'food': 'खाना',
    'order': 'ऑर्डर',
    'shopping': 'खरीदारी',
    'recharge': 'रिचार्ज',
    'booking': 'बुकिंग',
    'ticket': 'टिकट',
    'subscription': 'सब्सक्रिप्शन',
    'bill': 'बिल',
    'zomato': 'जोमैटो',
    'swiggy': 'स्विग्गी',
    'uber': 'उबर',
    'ola': 'ओला',
    'amazon': 'अमेज़न',
    'flipkart': 'फ्लिपकार्ट',
    'paytm': 'पेटीएम',
    'grocery': 'किराना',
    'medicine': 'दवाई',
    'restaurant': 'रेस्टोरेंट',
}

# Common merchant abbreviations
MERCHANT_ABBREVIATIONS = {
    'starbucks': 'STRBKS',
    'amazon': 'AMZN',
    'flipkart': 'FLPKRT',
    'myntra': 'MYNTRA',
    'zomato': 'ZMTO',
    'swiggy': 'SWGGY',
    'dmart': 'DMRT',
    'bigbasket': 'BIGBSKT',
    'mcdonalds': 'MCD',
    'dominos': 'DOMINOS',
    'restaurant': 'RSTRNT',
    'pharmacy': 'PHRMCY',
}

# Common UPI/Indian payment noise patterns
UPI_PATTERNS = [
    "GPay UPI/{}",
    "PhonePe-{}",
    "Paytm/{}",
    "BHIM-{}",
    "UPI/{}",
    "GooglePay-{}",
]

# Typo patterns (character swaps, deletions)
TYPO_CHARS = 'abcdefghijklmnopqrstuvwxyz0123456789'


def augment_text(text: str, num_variations: int = 5) -> List[str]:
    """
    Generate synthetic variations of transaction descriptions.
    
    Augmentation strategies:
    1. Typo injection (character swaps, deletions)
    2. Random character substitution
    3. Hindi/Devanagari transliteration
    4. Abbreviation generation
    5. UPI/Indian merchant noise addition
    6. Case variations
    7. Whitespace noise
    
    Args:
        text: Original transaction description
        num_variations: Number of variations to generate
        
    Returns:
        List of augmented text variations (includes original)
    """
    if not text or not isinstance(text, str):
        return [text]
    
    variations = [text]  # Include original
    
    for _ in range(num_variations):
        # Randomly select augmentation strategy
        strategy = random.choice([
            'typo',
            'transliteration',
            'abbreviation',
            'upi_noise',
            'case_variation',
            'whitespace_noise',
            'character_swap',
        ])
        
        if strategy == 'typo':
            variations.append(_inject_typo(text))
        elif strategy == 'transliteration':
            variations.append(_add_transliteration(text))
        elif strategy == 'abbreviation':
            variations.append(_create_abbreviation(text))
        elif strategy == 'upi_noise':
            variations.append(_add_upi_noise(text))
        elif strategy == 'case_variation':
            variations.append(_vary_case(text))
        elif strategy == 'whitespace_noise':
            variations.append(_add_whitespace_noise(text))
        elif strategy == 'character_swap':
            variations.append(_swap_characters(text))
    
    # Remove duplicates while preserving order
    seen = set()
    unique_variations = []
    for var in variations:
        if var not in seen:
            seen.add(var)
            unique_variations.append(var)
    
    return unique_variations


def _inject_typo(text: str) -> str:
    """Inject random typos (character deletion or duplication)."""
    words = text.split()
    
    if not words:
        return text
    
    # Select random word to modify
    idx = random.randint(0, len(words) - 1)
    word = words[idx]
    
    if len(word) < 3:
        return text
    
    # Random typo type
    typo_type = random.choice(['delete', 'duplicate', 'substitute'])
    
    if typo_type == 'delete' and len(word) > 2:
        # Delete random character
        pos = random.randint(0, len(word) - 1)
        word = word[:pos] + word[pos+1:]
    
    elif typo_type == 'duplicate':
        # Duplicate random character
        pos = random.randint(0, len(word) - 1)
        word = word[:pos] + word[pos] + word[pos:]
    
    elif typo_type == 'substitute':
        # Substitute random character
        pos = random.randint(0, len(word) - 1)
        new_char = random.choice(TYPO_CHARS)
        word = word[:pos] + new_char + word[pos+1:]
    
    words[idx] = word
    return ' '.join(words)


def _swap_characters(text: str) -> str:
    """Swap adjacent characters in a word."""
    words = text.split()
    
    if not words:
        return text
    
    # Select random word
    idx = random.randint(0, len(words) - 1)
    word = words[idx]
    
    if len(word) < 2:
        return text
    
    # Swap adjacent characters
    pos = random.randint(0, len(word) - 2)
    word_list = list(word)
    word_list[pos], word_list[pos+1] = word_list[pos+1], word_list[pos]
    words[idx] = ''.join(word_list)
    
    return ' '.join(words)


def _add_transliteration(text: str) -> str:
    """Add Hindi/Devanagari transliteration to text."""
    words = text.lower().split()
    
    # Replace words with Hindi equivalents
    for i, word in enumerate(words):
        if word in TRANSLITERATION_MAP:
            # 50% chance to transliterate
            if random.random() < 0.5:
                words[i] = TRANSLITERATION_MAP[word]
    
    return ' '.join(words)


def _create_abbreviation(text: str) -> str:
    """Create abbreviations using merchant-specific abbreviations or vowel removal."""
    words = text.lower().split()
    
    if not words:
        return text
    
    # First try merchant-specific abbreviations
    for i, word in enumerate(words):
        if word in MERCHANT_ABBREVIATIONS:
            words[i] = MERCHANT_ABBREVIATIONS[word]
            return ' '.join(words)
    
    # Fallback: select random word to abbreviate
    idx = random.randint(0, len(words) - 1)
    word = words[idx]
    
    if len(word) <= 3:
        return text
    
    # Remove vowels (keep first character)
    vowels = 'aeiouAEIOU'
    abbreviated = word[0] + ''.join([c for c in word[1:] if c not in vowels])
    
    # If too short, just take first 3-4 characters
    if len(abbreviated) < 2:
        abbreviated = word[:random.randint(3, 4)].upper()
    
    words[idx] = abbreviated.upper()
    return ' '.join(words)


def _add_upi_noise(text: str) -> str:
    """Add UPI/Indian payment system noise."""
    # Generate random UPI reference number
    upi_ref = ''.join([str(random.randint(0, 9)) for _ in range(random.randint(6, 10))])
    
    # Select random UPI pattern
    pattern = random.choice(UPI_PATTERNS)
    noise = pattern.format(upi_ref)
    
    # Add noise at beginning or end
    if random.random() < 0.5:
        return f"{noise} {text}"
    else:
        return f"{text} {noise}"


def _vary_case(text: str) -> str:
    """Randomly vary the case of the text."""
    case_type = random.choice(['upper', 'lower', 'title', 'random'])
    
    if case_type == 'upper':
        return text.upper()
    elif case_type == 'lower':
        return text.lower()
    elif case_type == 'title':
        return text.title()
    elif case_type == 'random':
        # Random case for each character
        return ''.join([c.upper() if random.random() < 0.5 else c.lower() for c in text])
    
    return text


def _add_whitespace_noise(text: str) -> str:
    """Add or remove whitespace randomly."""
    noise_type = random.choice(['add', 'remove', 'duplicate'])
    
    if noise_type == 'add':
        # Add random spaces
        words = text.split()
        idx = random.randint(0, len(words))
        words.insert(idx, '')
        return ' '.join(words)
    
    elif noise_type == 'remove':
        # Remove some spaces
        return text.replace(' ', '', random.randint(1, 2))
    
    elif noise_type == 'duplicate':
        # Duplicate spaces
        return re.sub(r' ', '  ', text, count=random.randint(1, 3))
    
    return text


def augment_dataset(texts: List[str], labels: List[str], 
                   augmentation_factor: int = 3) -> tuple:
    """
    Augment entire dataset with synthetic variations.
    
    Args:
        texts: List of transaction descriptions
        labels: Corresponding category labels
        augmentation_factor: Number of variations per sample
        
    Returns:
        Tuple of (augmented_texts, augmented_labels)
    """
    augmented_texts = []
    augmented_labels = []
    
    for text, label in zip(texts, labels):
        # Add original
        augmented_texts.append(text)
        augmented_labels.append(label)
        
        # Generate variations
        variations = augment_text(text, num_variations=augmentation_factor)
        
        # Add variations (skip first one as it's the original)
        for variation in variations[1:]:
            augmented_texts.append(variation)
            augmented_labels.append(label)
    
    return augmented_texts, augmented_labels


if __name__ == "__main__":
    # Test augmentation
    test_texts = [
        "Starbucks Coffee Purchase",
        "Zomato Food Delivery",
        "Amazon Shopping",
        "Metro Card Recharge",
        "Flipkart Electronics",
    ]
    
    print("Testing Data Augmentation:\n")
    print("=" * 80)
    
    for text in test_texts:
        print(f"\nOriginal: {text}")
        print("Variations:")
        
        variations = augment_text(text, num_variations=5)
        for i, var in enumerate(variations[1:], 1):  # Skip original
            print(f"  {i}. {var}")
        
        print("-" * 80)
