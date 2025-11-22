
from googletrans import Translator
import re

class TranslationService:
    
    _translator = None
    
    @classmethod
    def get_translator(cls):
        if cls._translator is None:
            cls._translator = Translator()
        return cls._translator
    
    @classmethod
    def is_english(cls, text):
        if not text:
            return True
        
        ascii_chars = sum(1 for c in text if ord(c) < 128)
        total_chars = len(text)
        
        return (ascii_chars / total_chars) > 0.8 if total_chars > 0 else True
    
    @classmethod
    def translate_to_english(cls, text, source_lang='auto'):
        if not text or not text.strip():
            return text, 'en', False
        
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
            return text, 'unknown', False
    
    @classmethod
    def translate_transaction_description(cls, description):
        translated, lang, was_translated = cls.translate_to_english(description)
        
        return {
            'original': description,
            'translated': translated,
            'language': lang,
            'was_translated': was_translated
        }
