"""
Translation Service
Handles translation of non-English text to English for better model predictions
"""

from googletrans import Translator
import re


class TranslationService:
    """Service for translating text to English"""
    
    _translator = None
    
    @classmethod
    def get_translator(cls):
        """Get or create translator instance (singleton)"""
        if cls._translator is None:
            cls._translator = Translator()
        return cls._translator
    
    @classmethod
    def is_english(cls, text):
        """
        Check if text is primarily English
        
        Args:
            text (str): Text to check
            
        Returns:
            bool: True if text appears to be English
        """
        if not text:
            return True
        
        # Check if text contains primarily ASCII characters
        ascii_chars = sum(1 for c in text if ord(c) < 128)
        total_chars = len(text)
        
        # If more than 80% ASCII, consider it English
        return (ascii_chars / total_chars) > 0.8 if total_chars > 0 else True
    
    @classmethod
    def translate_to_english(cls, text, source_lang='auto'):
        """
        Translate text to English if needed
        
        Args:
            text (str): Text to translate
            source_lang (str): Source language code (default: 'auto' for auto-detection)
            
        Returns:
            tuple: (translated_text, detected_language, was_translated)
        """
        if not text or not text.strip():
            return text, 'en', False
        
        # Check if translation is needed
        if cls.is_english(text):
            return text, 'en', False
        
        try:
            translator = cls.get_translator()
            result = translator.translate(text, src=source_lang, dest='en')
            
            detected_lang = result.src if hasattr(result, 'src') else 'unknown'
            translated_text = result.text if hasattr(result, 'text') else text
            
            print(f"🌍 Translation: '{text}' ({detected_lang}) → '{translated_text}' (en)")
            
            return translated_text, detected_lang, True
            
        except Exception as e:
            print(f"⚠️ Translation error: {e}")
            # If translation fails, return original text
            return text, 'unknown', False
    
    @classmethod
    def translate_transaction_description(cls, description):
        """
        Translate transaction description to English for model prediction
        
        Args:
            description (str): Transaction description
            
        Returns:
            dict: {
                'original': original text,
                'translated': translated text,
                'language': detected language,
                'was_translated': bool
            }
        """
        translated, lang, was_translated = cls.translate_to_english(description)
        
        return {
            'original': description,
            'translated': translated,
            'language': lang,
            'was_translated': was_translated
        }
