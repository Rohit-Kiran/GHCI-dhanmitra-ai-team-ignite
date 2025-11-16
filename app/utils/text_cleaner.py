"""
Text Cleaning Utility
Sanitizes and normalizes transaction descriptions
"""

import re
import sys
from pathlib import Path

# Add parent directory to path for importing src modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.preprocess import clean_description as src_clean_description


def clean_transaction_text(raw_text):
    """
    Clean and normalize transaction text using existing preprocessing logic
    
    Args:
        raw_text (str): Raw transaction description
        
    Returns:
        str: Cleaned and normalized text
    """
    if not raw_text or not isinstance(raw_text, str):
        return ""
    
    try:
        # Use existing preprocessing from src/preprocess.py
        cleaned = src_clean_description(raw_text)
        return cleaned
    except Exception as e:
        print(f"⚠️  Error cleaning text: {e}")
        # Fallback to basic cleaning
        return basic_clean(raw_text)


def basic_clean(text):
    """
    Basic text cleaning fallback
    
    Args:
        text (str): Input text
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower().strip()
    
    # Remove fraud prefix
    text = re.sub(r'^\s*fraud\s+', '', text, flags=re.IGNORECASE)
    
    # Remove UPI references
    text = re.sub(r'upi[/:\-\s]*\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'(gpay|phonepe|paytm)[/:\-]*\d+', '', text, flags=re.IGNORECASE)
    
    # Remove transaction IDs
    text = re.sub(r'txn[/:\-]*\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'ref[/:\-]*\d+', '', text, flags=re.IGNORECASE)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def normalize_merchant_name(merchant_name):
    """
    Normalize merchant name for database storage and matching
    
    Args:
        merchant_name (str): Raw merchant name
        
    Returns:
        str: Normalized merchant name
    """
    if not merchant_name or not isinstance(merchant_name, str):
        return ""
    
    # Clean the text first
    normalized = clean_transaction_text(merchant_name)
    
    # Additional normalization for merchant names
    # Remove common suffixes
    normalized = re.sub(r'\s+(pvt|ltd|limited|inc|llc|corporation|corp)\.?\s*$', '', normalized, flags=re.IGNORECASE)
    
    # Trim to reasonable length
    if len(normalized) > 255:
        normalized = normalized[:255]
    
    return normalized.strip()


def extract_merchant_from_description(description):
    """
    Attempt to extract merchant name from transaction description
    
    Args:
        description (str): Transaction description
        
    Returns:
        str: Extracted merchant name or original description
    """
    if not description:
        return ""
    
    # Clean first
    cleaned = clean_transaction_text(description)
    
    # Simple heuristic: take first 2-3 words as merchant name
    words = cleaned.split()
    if len(words) >= 2:
        # Take first 2-3 significant words
        merchant_words = []
        for word in words[:5]:
            if len(word) > 2:  # Skip very short words
                merchant_words.append(word)
            if len(merchant_words) >= 3:
                break
        
        if merchant_words:
            return ' '.join(merchant_words)
    
    return cleaned[:100]  # Fallback to first 100 chars
