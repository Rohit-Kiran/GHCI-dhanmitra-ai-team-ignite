
from datetime import datetime
from app.db import db
from app.models import Feedback, Category, Transaction

class FeedbackService:
    
    @staticmethod
    def submit_feedback(transaction_id, corrected_category, user_id, note=None):
        transaction = Transaction.query.get(transaction_id)
        if not transaction:
            raise ValueError(f"Transaction {transaction_id} not found")
        
        category = Category.query.filter_by(name=corrected_category).first()
        if not category:
            raise ValueError(f"Category '{corrected_category}' not found")
        
        from app.models import Prediction
        prediction = Prediction.query.filter_by(transaction_id=transaction_id).first()
        original_category = prediction.predicted_category if prediction else None
        
        try:
            feedback = Feedback(
                transaction_id=transaction_id,
                user_id=user_id,
                original_category=original_category,
                corrected_category=corrected_category,
                note=note,
                applied=False
            )
            
            db.session.add(feedback)
            db.session.commit()
            
            print(f"✅ Feedback saved: Transaction {transaction_id} -> Category {corrected_category}")
            
            unapplied_count = Feedback.query.filter_by(applied=False).count()
            print(f"📊 Unapplied feedback count: {unapplied_count}")
            
            if unapplied_count >= 10:
                print(f"🔄 Triggering automatic model retraining with {unapplied_count} feedback items...")
                try:
                    from app.services.retrain_service import RetrainService
                    RetrainService.retrain_model(include_feedback=True, min_feedback_count=10)
                    print("✅ Model retraining completed successfully")
                except Exception as retrain_error:
                    print(f"⚠️ Retraining failed (non-blocking): {retrain_error}")
            
            return feedback
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error saving feedback: {e}")
            raise RuntimeError(f"Failed to save feedback: {e}")
    
    @staticmethod
    def get_feedback_by_id(feedback_id):
        return Feedback.query.get(feedback_id)
    
    @staticmethod
    def get_feedback_for_transaction(transaction_id):
        return Feedback.query.filter_by(transaction_id=transaction_id)\
            .order_by(Feedback.created_at.desc())\
            .all()
    
    @staticmethod
    def get_unapplied_feedback(limit=None):
        query = Feedback.query.filter_by(applied=False)\
            .order_by(Feedback.created_at.asc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    @staticmethod
    def mark_feedback_as_applied(feedback_ids):
        try:
            updated_count = 0
            
            for feedback_id in feedback_ids:
                feedback = Feedback.query.get(feedback_id)
                if feedback and not feedback.applied:
                    feedback.applied = True
                    feedback.applied_at = datetime.utcnow()
                    updated_count += 1
            
            db.session.commit()
            return updated_count
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error marking feedback as applied: {e}")
            raise RuntimeError(f"Failed to mark feedback as applied: {e}")
    
    @staticmethod
    def get_user_feedback(user_id, limit=50, offset=0):
        query = Feedback.query.filter_by(user_id=user_id)\
            .order_by(Feedback.created_at.desc())
        
        total_count = query.count()
        feedback_list = query.limit(limit).offset(offset).all()
        
        return {
            'feedback': feedback_list,
            'total': total_count,
            'limit': limit,
            'offset': offset
        }
    
    @staticmethod
    def get_feedback_stats():
        total_feedback = Feedback.query.count()
        applied_feedback = Feedback.query.filter_by(applied=True).count()
        unapplied_feedback = Feedback.query.filter_by(applied=False).count()
        
        from sqlalchemy import func
        most_corrected = db.session.query(
            Category.name,
            func.count(Feedback.id).label('correction_count')
        ).join(
            Feedback, Category.id == Feedback.corrected_category_id
        ).group_by(
            Category.name
        ).order_by(
            func.count(Feedback.id).desc()
        ).limit(5).all()
        
        return {
            'total_feedback': total_feedback,
            'applied': applied_feedback,
            'unapplied': unapplied_feedback,
            'most_corrected_categories': [
                {'category': name, 'count': count} 
                for name, count in most_corrected
            ]
        }
