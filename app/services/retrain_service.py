"""
Retrain Service
Handles model retraining with feedback data
"""

import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path for importing src modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.db import db
from app.models import TrainingLog, Feedback, Transaction, Category
from app.services.feedback_service import FeedbackService
from app.services.prediction_service import reload_inference_engine
from app.config import Config


class RetrainService:
    """Service for model retraining orchestration"""
    
    @staticmethod
    def retrain_model(include_feedback=True, min_feedback_count=10):
        """
        Retrain the ML model with new feedback data
        
        Args:
            include_feedback (bool): Whether to include feedback corrections
            min_feedback_count (int): Minimum feedback required for retraining
            
        Returns:
            dict: Retraining results
            
        Raises:
            ValueError: If insufficient feedback for retraining
            RuntimeError: If retraining fails
        """
        start_time = datetime.utcnow()
        
        try:
            # Get unapplied feedback
            unapplied_feedback = FeedbackService.get_unapplied_feedback()
            
            if include_feedback and len(unapplied_feedback) < min_feedback_count:
                raise ValueError(
                    f"Insufficient feedback for retraining. "
                    f"Need at least {min_feedback_count}, got {len(unapplied_feedback)}"
                )
            
            print(f"🔄 Starting model retraining with {len(unapplied_feedback)} feedback samples...")
            
            # Prepare training data from feedback
            training_data = RetrainService._prepare_training_data(unapplied_feedback)
            
            # Call training module
            from src.train import train_model
            from config.settings import MODEL_DIR, DATA_DIR
            
            # Save feedback data to CSV for training
            feedback_csv = Path(DATA_DIR) / 'feedback_training.csv'
            RetrainService._save_feedback_to_csv(training_data, feedback_csv)
            
            # Retrain model
            print("🤖 Training model...")
            training_results = train_model(
                data_path=str(feedback_csv),
                model_dir=str(MODEL_DIR),
                test_size=0.2,
                random_state=42
            )
            
            # Calculate training duration
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            
            # Generate new model version
            new_version = RetrainService._generate_model_version()
            
            # Create training log
            training_log = TrainingLog(
                model_version=new_version,
                training_samples=len(training_data),
                accuracy=training_results.get('accuracy', 0.0),
                f1_score=training_results.get('f1_score', 0.0),
                feedback_count=len(unapplied_feedback),
                training_duration_seconds=duration,
                notes=f"Retrained with {len(unapplied_feedback)} feedback corrections"
            )
            
            db.session.add(training_log)
            
            # Mark feedback as applied
            feedback_ids = [f.id for f in unapplied_feedback]
            FeedbackService.mark_feedback_as_applied(feedback_ids)
            
            db.session.commit()
            
            # Reload inference engine with new model
            print("🔄 Reloading inference engine...")
            reload_inference_engine()
            
            print(f"✅ Model retrained successfully! New version: {new_version}")
            
            return {
                'success': True,
                'model_version': new_version,
                'training_samples': len(training_data),
                'feedback_applied': len(unapplied_feedback),
                'accuracy': training_results.get('accuracy', 0.0),
                'f1_score': training_results.get('f1_score', 0.0),
                'duration_seconds': duration,
                'training_log_id': training_log.id
            }
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Retraining failed: {e}")
            
            # Log failed training attempt
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            
            failed_log = TrainingLog(
                model_version="FAILED",
                training_samples=0,
                accuracy=0.0,
                f1_score=0.0,
                feedback_count=len(unapplied_feedback) if 'unapplied_feedback' in locals() else 0,
                training_duration_seconds=duration,
                notes=f"Training failed: {str(e)}"
            )
            
            db.session.add(failed_log)
            db.session.commit()
            
            raise RuntimeError(f"Model retraining failed: {e}")
    
    @staticmethod
    def _prepare_training_data(feedback_list):
        """
        Prepare training data from feedback
        
        Args:
            feedback_list (list): List of Feedback objects
            
        Returns:
            list: Training data tuples (text, category)
        """
        training_data = []
        
        for feedback in feedback_list:
            transaction = Transaction.query.get(feedback.transaction_id)
            category = Category.query.get(feedback.corrected_category_id)
            
            if transaction and category:
                text = transaction.cleaned_description or transaction.raw_description
                training_data.append((text, category.name))
        
        return training_data
    
    @staticmethod
    def _save_feedback_to_csv(training_data, csv_path):
        """
        Save training data to CSV file
        
        Args:
            training_data (list): List of (text, category) tuples
            csv_path (Path): Path to save CSV
        """
        import csv
        
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['description', 'category'])
            
            for text, category in training_data:
                writer.writerow([text, category])
    
    @staticmethod
    def _generate_model_version():
        """
        Generate new model version string
        
        Returns:
            str: New version (e.g., "v1.2.3")
        """
        # Get latest training log
        latest_log = TrainingLog.query\
            .filter(TrainingLog.model_version != 'FAILED')\
            .order_by(TrainingLog.created_at.desc())\
            .first()
        
        if not latest_log:
            return "v1.0.0"
        
        # Parse version
        try:
            version_parts = latest_log.model_version.replace('v', '').split('.')
            major, minor, patch = map(int, version_parts)
            
            # Increment patch version
            patch += 1
            
            return f"v{major}.{minor}.{patch}"
        except:
            return "v1.0.0"
    
    @staticmethod
    def get_training_history(limit=10):
        """
        Get model training history
        
        Args:
            limit (int): Maximum number of records
            
        Returns:
            list: List of TrainingLog objects
        """
        return TrainingLog.query\
            .order_by(TrainingLog.created_at.desc())\
            .limit(limit)\
            .all()
    
    @staticmethod
    def get_latest_model_info():
        """
        Get information about the latest trained model
        
        Returns:
            dict: Latest model information
        """
        latest_log = TrainingLog.query\
            .filter(TrainingLog.model_version != 'FAILED')\
            .order_by(TrainingLog.created_at.desc())\
            .first()
        
        if not latest_log:
            return {
                'model_version': Config.MODEL_VERSION,
                'trained_at': None,
                'accuracy': None,
                'f1_score': None,
                'training_samples': None
            }
        
        return {
            'model_version': latest_log.model_version,
            'trained_at': latest_log.created_at.isoformat(),
            'accuracy': latest_log.accuracy,
            'f1_score': latest_log.f1_score,
            'training_samples': latest_log.training_samples,
            'feedback_count': latest_log.feedback_count,
            'duration_seconds': latest_log.training_duration_seconds
        }
