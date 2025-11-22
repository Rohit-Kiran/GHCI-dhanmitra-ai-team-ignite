
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.preprocess import clean_description as src_clean_description

def clean_transaction_text(raw_text):
    if not raw_text or not isinstance(raw_text, str):
        return ""
    
    try:
        cleaned = src_clean_description(raw_text)
        return cleaned
    except Exception as e:
        print(f"⚠️  Error cleaning text: {e}")
        return basic_clean(raw_text)

def basic_clean(text):
    if not text:
        return ""
    
    text = text.lower().strip()
    
    text = re.sub(r'^\s*fraud\s+', '', text, flags=re.IGNORECASE)
    
    text = re.sub(r'upi[/:\-\s]*\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'(gpay|phonepe|paytm)[/:\-]*\d+', '', text, flags=re.IGNORECASE)
    
    text = re.sub(r'txn[/:\-]*\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'ref[/:\-]*\d+', '', text, flags=re.IGNORECASE)
    
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def normalize_merchant_name(merchant_name):
    if not merchant_name or not isinstance(merchant_name, str):
        return ""
    
    normalized = clean_transaction_text(merchant_name)
    
    normalized = re.sub(r'\s+(pvt|ltd|limited|inc|llc|corporation|corp)\.?\s*$', '', normalized, flags=re.IGNORECASE)
    
    if len(normalized) > 255:
        normalized = normalized[:255]
    
    return normalized.strip()

def extract_merchant_from_description(description):
    if not description:
        return ""
    
    cleaned = clean_transaction_text(description)
    
    words = cleaned.split()
    if len(words) >= 2:
        merchant_words = []
        for word in words[:5]:
            if len(word) > 2:
                merchant_words.append(word)
            if len(merchant_words) >= 3:
                break
        
        if merchant_words:
            return ' '.join(merchant_words)
    
    return cleaned[:100]
