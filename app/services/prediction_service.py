"""
Prediction Service
Handles ML model predictions and storage
"""

import sys
from pathlib import Path

# Add parent directory to path for importing src modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.db import db
from app.models import Prediction, Category
from app.config import Config

# Global ML model instance (loaded once for performance)
_inference_engine = None


def get_inference_engine():
    """
    Get or initialize the inference engine (singleton pattern)
    
    Returns:
        InferenceEngine: ML inference engine instance
    """
    global _inference_engine
    
    if _inference_engine is None:
        try:
            from src.inference import InferenceEngine
            print("📦 Loading ML model...")
            _inference_engine = InferenceEngine()
            print("✅ ML model loaded successfully")
        except Exception as e:
            print(f"❌ Error loading ML model: {e}")
            raise RuntimeError(f"Failed to load ML model: {e}")
    
    return _inference_engine


def reload_inference_engine():
    """
    Reload the inference engine (call after retraining)
    """
    global _inference_engine
    _inference_engine = None
    return get_inference_engine()


class PredictionService:
    """Service for ML predictions"""
    
    @staticmethod
    def predict_category(transaction, model_version=None):
        """
        Predict category for a transaction using ML model
        
        Args:
            transaction: Transaction object
            model_version (str): Model version (optional, uses default if None)
            
        Returns:
            Prediction: Created prediction object
            
        Raises:
            RuntimeError: If model prediction fails
        """
        try:
            # Get inference engine
            engine = get_inference_engine()
            
            # Use cleaned description for prediction
            text = transaction.cleaned_description or transaction.raw_description
            
            # Translate to English if needed
            from app.services.translation_service import TranslationService
            translation_result = TranslationService.translate_transaction_description(text)
            
            if translation_result['was_translated']:
                # Use translated text for prediction
                text = translation_result['translated']
                print(f"🌍 Using translated text for prediction: {translation_result['original']} → {text}")
            
            # Get prediction from ML model
            result = engine.predict_category(text)
            
            predicted_category_name = result['predicted_category']
            confidence = result['confidence']
            
            # Get category from database
            category = Category.query.filter_by(name=predicted_category_name).first()
            
            if not category:
                # Create category if it doesn't exist
                category = Category(
                    name=predicted_category_name,
                    description=f"Auto-created category: {predicted_category_name}"
                )
                db.session.add(category)
                db.session.flush()
            
            # Create prediction record
            prediction = Prediction(
                transaction_id=transaction.id,
                predicted_category=predicted_category_name,
                confidence=confidence,
                model_version=model_version or Config.MODEL_VERSION,
                explanation=result.get('explanation', '')
            )
            
            db.session.add(prediction)
            db.session.commit()
            
            return prediction
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Prediction error: {e}")
            raise RuntimeError(f"Failed to predict category: {e}")
    
    @staticmethod
    def get_prediction_by_transaction_id(transaction_id):
        """
        Get the most recent prediction for a transaction
        
        Args:
            transaction_id (int): Transaction ID
            
        Returns:
            Prediction: Most recent prediction or None
        """
        return Prediction.query.filter_by(transaction_id=transaction_id)\
            .order_by(Prediction.created_at.desc())\
            .first()
    
    @staticmethod
    def get_all_predictions_for_transaction(transaction_id):
        """
        Get all predictions for a transaction (including re-predictions)
        
        Args:
            transaction_id (int): Transaction ID
            
        Returns:
            list: List of Prediction objects
        """
        return Prediction.query.filter_by(transaction_id=transaction_id)\
            .order_by(Prediction.created_at.desc())\
            .all()
    
    @staticmethod
    def generate_explanation(transaction, prediction):
        """
        Generate detailed explanation for a prediction
        
        Args:
            transaction: Transaction object
            prediction: Prediction object
            
        Returns:
            dict: Explanation details
        """
        try:
            from src.explainability import ExplainabilityEngine
            from src.model import TransactionClassifier
            from config.settings import MODEL_DIR
            
            # Load model for explanation
            classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
            classifier.load()
            
            engine = ExplainabilityEngine(classifier)
            
            # Get explanation
            text = transaction.cleaned_description or transaction.raw_description
            explanation = engine.explain_logistic_regression(text)
            
            return {
                'method': 'logistic_regression',
                'predicted_category': explanation.get('predicted_category'),
                'confidence': explanation.get('confidence'),
                'explanation_text': explanation.get('explanation_text', ''),
                'top_features': explanation.get('top_positive_features', [])[:5]
            }
            
        except Exception as e:
            print(f"⚠️  Could not generate explanation: {e}")
            return {
                'method': 'simple',
                'predicted_category': prediction.predicted_category,
                'confidence': prediction.confidence,
                'explanation_text': f"Predicted as {prediction.predicted_category} with {prediction.confidence*100:.1f}% confidence"
            }
