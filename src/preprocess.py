
import re
import unicodedata
from typing import Optional

TYPO_CORRECTIONS = {
    'STRBKS': 'Starbucks',
    'AMZN': 'Amazon',
    'FLPKRT': 'Flipkart',
    'MYNTRA': 'Myntra',
    'ZMTO': 'Zomato',
    'SWGGY': 'Swiggy',
    'UBER': 'Uber',
    'OLA': 'Ola',
    'DMART': 'DMart',
    'BIGBSKT': 'BigBasket',
    'CCD': 'Cafe Coffee Day',
    'MCDONALDS': "McDonald's",
    'KFC': 'KFC',
    'DOMINOS': 'Dominos',
    'PIZZAHUT': 'Pizza Hut',
    'HPCL': 'HPCL',
    'IOCL': 'IOCL',
    'BPCL': 'BPCL',
    'PAYTM': 'Paytm',
    'GPAY': 'Google Pay',
    'PHONEPE': 'PhonePe',
    'BHIM': 'BHIM',
    'METRO': 'Metro',
    'RAPIDO': 'Rapido',
}

ABBREVIATIONS = {
    'TXN': 'Transaction',
    'POS': 'Point of Sale',
    'ATM': 'ATM',
    'UPI': 'UPI',
    'NEFT': 'NEFT',
    'RTGS': 'RTGS',
    'IMPS': 'IMPS',
    'REF': 'Reference',
    'PMT': 'Payment',
    'TRF': 'Transfer',
    'PUR': 'Purchase',
    'DBT': 'Debit',
    'CDT': 'Credit',
}

def clean_description(text: str) -> str:
    if not text or not isinstance(text, str):
        return ""
    
    text = text.lower()
    
    text = re.sub(r'^\s*fraud\s+', '', text)
    
    text = unicodedata.normalize('NFKD', text)
    
    text = re.sub(r'[x*]{4}\d{4}', '', text)
    text = re.sub(r'\*+\d{4}', '', text)
    
    text = re.sub(r'(ref|txn|tid|rid|id)[:\s]*\d+', '', text)
    
    text = re.sub(r'upi[/:\-\s]*\d+', '', text)
    text = re.sub(r'(gpay|phonepe|paytm|bhim)[/:\-]\d+', '', text)
    
    text = re.sub(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', '', text)
    
    text = re.sub(r'\d{1,2}:\d{2}(:\d{2})?', '', text)
    
    text = re.sub(r'\b\d{6,}\b', '', text)
    
    for typo, correct in TYPO_CORRECTIONS.items():
        text = re.sub(r'\b' + typo.lower() + r'\b', correct.lower(), text)
    
    text = re.sub(r'[\u0900-\u097F]+', '', text)
    
    text = re.sub(r'[^a-z0-9\s\'-]', ' ', text)
    
    words = text.split()
    expanded_words = []
    for word in words:
        word_upper = word.upper()
        if word_upper in ABBREVIATIONS:
            expanded_words.append(ABBREVIATIONS[word_upper].lower())
        else:
            expanded_words.append(word)
    text = ' '.join(expanded_words)
    
    text = re.sub(r'\s+', ' ', text).strip()
    
    words = [w for w in text.split() if len(w) > 1]
    text = ' '.join(words)
    
    return text

def extract_merchant_name(text: str) -> Optional[str]:
    text = clean_description(text)
    
    if not text:
        return None
    
    words = text.split()
    
    if not words:
        return None
    
    noise_words = {'payment', 'purchase', 'transaction', 'upi', 'transfer', 
                   'to', 'from', 'at', 'via', 'using'}
    
    for word in words:
        if word not in noise_words and len(word) > 2:
            return word.capitalize()
    
    return words[0].capitalize() if words else None

def normalize_amount(amount: str) -> float:
    if isinstance(amount, (int, float)):
        return float(amount)
    
    amount = str(amount)
    amount = re.sub(r'[₹$,Rs\.\s]', '', amount)
    
    try:
        return float(amount)
    except (ValueError, TypeError):
        return 0.0

def is_valid_transaction(text: str, min_length: int = 3) -> bool:
    cleaned = clean_description(text)
    
    if not cleaned:
        return False
    
    word_count = len(cleaned.split())
    
    return word_count >= min_length

if __name__ == "__main__":
    test_descriptions = [
        "STRBKS COFFEE POS TXN *1234 REF:123456789",
        "Zomato डिलीवरी Payment UPI/987654321",
        "AMZN Shopping 12/11/2024 15:30:45",
        "GPay-PhonePe-1234567 to SWGGY Food",
        "CCD CAFE COFFEE DAY ****5678",
        "Metro Card Recharge BMRCL",
        "FLPKRT Electronics Purchase REF789456",
    ]
    
    print("Testing Text Preprocessing:\n")
    print("=" * 80)
    
    for desc in test_descriptions:
        cleaned = clean_description(desc)
        merchant = extract_merchant_name(desc)
        is_valid = is_valid_transaction(desc)
        
        print(f"\nOriginal: {desc}")
        print(f"Cleaned:  {cleaned}")
        print(f"Merchant: {merchant}")
        print(f"Valid:    {is_valid}")
        print("-" * 80)
