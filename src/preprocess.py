"""
DhanMitra AI - Text Preprocessing Module
Handles cleaning, normalization, and processing of transaction descriptions.
"""

import re
import unicodedata
from typing import Optional


# Common merchant typo corrections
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

# Abbreviation expansion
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
    """
    Clean, normalize, and handle noisy/multilingual transaction descriptions.
    
    Steps:
    1. Lowercase conversion
    2. Unicode normalization
    3. Remove POS transaction metadata (card numbers, reference IDs)
    4. Fix common merchant typos
    5. Remove special characters (keep alphanumeric and spaces)
    6. Strip excessive whitespace
    7. Handle Devanagari/Hindi mixed text
    8. Expand common abbreviations
    
    Args:
        text: Raw transaction description
        
    Returns:
        Cleaned and normalized transaction description
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Step 1: Convert to lowercase
    text = text.lower()
    
    # Step 1.5: Remove 'fraud' prefix (critical for dataset quality)
    # Example: "fraud towne llc" → "towne llc"
    text = re.sub(r'^\s*fraud\s+', '', text)
    
    # Step 2: Unicode normalization (NFKD: Compatibility decomposition)
    text = unicodedata.normalize('NFKD', text)
    
    # Step 3: Remove POS metadata patterns
    # Remove card last 4 digits: xxxx1234, *1234, etc.
    text = re.sub(r'[x*]{4}\d{4}', '', text)
    text = re.sub(r'\*+\d{4}', '', text)
    
    # Remove reference/transaction IDs: REF123456, TXN:123456, etc.
    text = re.sub(r'(ref|txn|tid|rid|id)[:\s]*\d+', '', text)
    
    # Remove UPI IDs and numbers: UPI/123456789, GPay-123456
    text = re.sub(r'upi[/:\-\s]*\d+', '', text)
    text = re.sub(r'(gpay|phonepe|paytm|bhim)[/:\-]\d+', '', text)
    
    # Remove date patterns: DD/MM/YYYY, DD-MM-YYYY
    text = re.sub(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', '', text)
    
    # Remove time patterns: HH:MM:SS, HH:MM
    text = re.sub(r'\d{1,2}:\d{2}(:\d{2})?', '', text)
    
    # Remove standalone numbers (likely IDs)
    text = re.sub(r'\b\d{6,}\b', '', text)
    
    # Step 4: Fix common merchant typos (case-insensitive replacement)
    for typo, correct in TYPO_CORRECTIONS.items():
        text = re.sub(r'\b' + typo.lower() + r'\b', correct.lower(), text)
    
    # Step 5: Handle Devanagari/Hindi text
    # Remove Devanagari characters (Unicode range: \u0900-\u097F)
    # Optionally, you could transliterate instead of removing
    text = re.sub(r'[\u0900-\u097F]+', '', text)
    
    # Step 6: Remove special characters (keep alphanumeric, spaces, and basic punctuation)
    text = re.sub(r'[^a-z0-9\s\'-]', ' ', text)
    
    # Step 7: Expand common abbreviations
    words = text.split()
    expanded_words = []
    for word in words:
        word_upper = word.upper()
        if word_upper in ABBREVIATIONS:
            expanded_words.append(ABBREVIATIONS[word_upper].lower())
        else:
            expanded_words.append(word)
    text = ' '.join(expanded_words)
    
    # Step 8: Strip excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Final cleanup: remove very short tokens (likely noise)
    words = [w for w in text.split() if len(w) > 1]
    text = ' '.join(words)
    
    return text


def extract_merchant_name(text: str) -> Optional[str]:
    """
    Extract likely merchant name from transaction description.
    Uses heuristics to identify the main merchant/vendor.
    
    Args:
        text: Cleaned transaction description
        
    Returns:
        Extracted merchant name or None
    """
    text = clean_description(text)
    
    if not text:
        return None
    
    # Split into words
    words = text.split()
    
    if not words:
        return None
    
    # Heuristic: First meaningful word is often the merchant
    # Filter out common noise words
    noise_words = {'payment', 'purchase', 'transaction', 'upi', 'transfer', 
                   'to', 'from', 'at', 'via', 'using'}
    
    for word in words:
        if word not in noise_words and len(word) > 2:
            return word.capitalize()
    
    return words[0].capitalize() if words else None


def normalize_amount(amount: str) -> float:
    """
    Normalize amount strings to float values.
    
    Args:
        amount: Amount string (e.g., "₹1,234.56", "1234.56", "Rs. 1234")
        
    Returns:
        Normalized float amount
    """
    if isinstance(amount, (int, float)):
        return float(amount)
    
    # Remove currency symbols and commas
    amount = str(amount)
    amount = re.sub(r'[₹$,Rs\.\s]', '', amount)
    
    try:
        return float(amount)
    except (ValueError, TypeError):
        return 0.0


def is_valid_transaction(text: str, min_length: int = 3) -> bool:
    """
    Validate if transaction description is meaningful.
    
    Args:
        text: Transaction description
        min_length: Minimum word count for valid transaction
        
    Returns:
        True if transaction is valid, False otherwise
    """
    cleaned = clean_description(text)
    
    if not cleaned:
        return False
    
    # Check minimum word count
    word_count = len(cleaned.split())
    
    return word_count >= min_length


if __name__ == "__main__":
    # Test cases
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
