
import random
import re
from typing import List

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

UPI_PATTERNS = [
    "GPay UPI/{}",
    "PhonePe-{}",
    "Paytm/{}",
    "BHIM-{}",
    "UPI/{}",
    "GooglePay-{}",
]

TYPO_CHARS = 'abcdefghijklmnopqrstuvwxyz0123456789'

def augment_text(text: str, num_variations: int = 5) -> List[str]:
    if not text or not isinstance(text, str):
        return [text]
    
    variations = [text]
    for _ in range(num_variations):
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
    
    seen = set()
    unique_variations = []
    for var in variations:
        if var not in seen:
            seen.add(var)
            unique_variations.append(var)
    
    return unique_variations

def _inject_typo(text: str) -> str:
    words = text.split()
    
    if not words:
        return text
    
    idx = random.randint(0, len(words) - 1)
    word = words[idx]
    
    if len(word) < 3:
        return text
    
    typo_type = random.choice(['delete', 'duplicate', 'substitute'])
    
    if typo_type == 'delete' and len(word) > 2:
        pos = random.randint(0, len(word) - 1)
        word = word[:pos] + word[pos+1:]
    
    elif typo_type == 'duplicate':
        pos = random.randint(0, len(word) - 1)
        word = word[:pos] + word[pos] + word[pos:]
    
    elif typo_type == 'substitute':
        pos = random.randint(0, len(word) - 1)
        new_char = random.choice(TYPO_CHARS)
        word = word[:pos] + new_char + word[pos+1:]
    
    words[idx] = word
    return ' '.join(words)

def _swap_characters(text: str) -> str:
    words = text.split()
    
    if not words:
        return text
    
    idx = random.randint(0, len(words) - 1)
    word = words[idx]
    
    if len(word) < 2:
        return text
    
    pos = random.randint(0, len(word) - 2)
    word_list = list(word)
    word_list[pos], word_list[pos+1] = word_list[pos+1], word_list[pos]
    words[idx] = ''.join(word_list)
    
    return ' '.join(words)

def _add_transliteration(text: str) -> str:
    words = text.lower().split()
    
    for i, word in enumerate(words):
        if word in TRANSLITERATION_MAP:
            if random.random() < 0.5:
                words[i] = TRANSLITERATION_MAP[word]
    
    return ' '.join(words)

def _create_abbreviation(text: str) -> str:
    words = text.lower().split()
    
    if not words:
        return text
    
    for i, word in enumerate(words):
        if word in MERCHANT_ABBREVIATIONS:
            words[i] = MERCHANT_ABBREVIATIONS[word]
            return ' '.join(words)
    
    idx = random.randint(0, len(words) - 1)
    word = words[idx]
    
    if len(word) <= 3:
        return text
    
    vowels = 'aeiouAEIOU'
    abbreviated = word[0] + ''.join([c for c in word[1:] if c not in vowels])
    
    if len(abbreviated) < 2:
        abbreviated = word[:random.randint(3, 4)].upper()
    
    words[idx] = abbreviated.upper()
    return ' '.join(words)

def _add_upi_noise(text: str) -> str:
    upi_ref = ''.join([str(random.randint(0, 9)) for _ in range(random.randint(6, 10))])
    
    pattern = random.choice(UPI_PATTERNS)
    noise = pattern.format(upi_ref)
    
    if random.random() < 0.5:
        return f"{noise} {text}"
    else:
        return f"{text} {noise}"

def _vary_case(text: str) -> str:
    case_type = random.choice(['upper', 'lower', 'title', 'random'])
    
    if case_type == 'upper':
        return text.upper()
    elif case_type == 'lower':
        return text.lower()
    elif case_type == 'title':
        return text.title()
    elif case_type == 'random':
        return ''.join([c.upper() if random.random() < 0.5 else c.lower() for c in text])
    
    return text

def _add_whitespace_noise(text: str) -> str:
    noise_type = random.choice(['add', 'remove', 'duplicate'])
    
    if noise_type == 'add':
        words = text.split()
        idx = random.randint(0, len(words))
        words.insert(idx, '')
        return ' '.join(words)
    
    elif noise_type == 'remove':
        return text.replace(' ', '', random.randint(1, 2))
    
    elif noise_type == 'duplicate':
        return re.sub(r' ', '  ', text, count=random.randint(1, 3))
    
    return text

def augment_dataset(texts: List[str], labels: List[str], 
                   augmentation_factor: int = 3) -> tuple:
    augmented_texts = []
    augmented_labels = []
    
    for text, label in zip(texts, labels):
        augmented_texts.append(text)
        augmented_labels.append(label)
        
        variations = augment_text(text, num_variations=augmentation_factor)
        
        for variation in variations[1:]:
            augmented_texts.append(variation)
            augmented_labels.append(label)
    
    return augmented_texts, augmented_labels

if __name__ == "__main__":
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
        for i, var in enumerate(variations[1:], 1):
            print(f"  {i}. {var}")
        
        print("-" * 80)
