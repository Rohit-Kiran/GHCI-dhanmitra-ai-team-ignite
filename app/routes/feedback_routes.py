"""
Feedback Routes
Handles user feedback and corrections
"""

from flask import Blueprint, request, jsonify

from app.services import FeedbackService
from app.utils import success_response, error_response, validation_error_response, not_found_response


feedback_bp = Blueprint('feedback', __name__, url_prefix='/api')


@feedback_bp.route('/feedback', methods=['POST'])
def submit_feedback():
    """
    Submit user feedback for a transaction prediction
    
    Request Body:
    {
        "transaction_id": 123,
        "corrected_category_id": 5,
        "user_id": "user123",
        "note": "This should be Food & Dining, not Entertainment"  # Optional
    }
    
    Response:
    {
        "success": true,
        "message": "Feedback submitted successfully",
        "data": {
            "feedback_id": 456,
            "feedback": {...}
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return validation_error_response({"error": "Request body is required"})
        
        # Validate required fields
        required_fields = ['transaction_id', 'corrected_category_id', 'user_id']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return validation_error_response({
                "missing_fields": missing_fields,
                "message": f"Missing required fields: {', '.join(missing_fields)}"
            })
        
        transaction_id = data.get('transaction_id')
        corrected_category_id = data.get('corrected_category_id')
        user_id = data.get('user_id', '').strip()
        note = data.get('note', '').strip() or None
        
        # Validate types
        if not isinstance(transaction_id, int):
            return validation_error_response({"transaction_id": "Must be an integer"})
        
        if not isinstance(corrected_category_id, int):
            return validation_error_response({"corrected_category_id": "Must be an integer"})
        
        if not user_id:
            return validation_error_response({"user_id": "User ID cannot be empty"})
        
        # Submit feedback
        feedback = FeedbackService.submit_feedback(
            transaction_id=transaction_id,
            corrected_category_id=corrected_category_id,
            user_id=user_id,
            note=note
        )
        
        return success_response(
            data={
                'feedback_id': feedback.id,
                'feedback': feedback.to_dict()
            },
            message="Feedback submitted successfully"
        )
        
    except ValueError as e:
        return not_found_response(message=str(e))
    except Exception as e:
        print(f"❌ Feedback submission error: {e}")
        return error_response(
            message="Failed to submit feedback",
            errors={"error": str(e)}
        )


@feedback_bp.route('/feedback/<int:feedback_id>', methods=['GET'])
def get_feedback(feedback_id):
    """
    Get feedback by ID
    
    Response:
    {
        "success": true,
        "data": {
            "feedback": {...}
        }
    }
    """
    try:
        feedback = FeedbackService.get_feedback_by_id(feedback_id)
        
        if not feedback:
            return not_found_response(message=f"Feedback {feedback_id} not found")
        
        return success_response(
            data={'feedback': feedback.to_dict()}
        )
        
    except Exception as e:
        print(f"❌ Error retrieving feedback: {e}")
        return error_response(
            message="Failed to retrieve feedback",
            errors={"error": str(e)}
        )


@feedback_bp.route('/feedback/transaction/<int:transaction_id>', methods=['GET'])
def get_transaction_feedback(transaction_id):
    """
    Get all feedback for a specific transaction
    
    Response:
    {
        "success": true,
        "data": {
            "transaction_id": 123,
            "feedback_count": 2,
            "feedback": [...]
        }
    }
    """
    try:
        feedback_list = FeedbackService.get_feedback_for_transaction(transaction_id)
        
        return success_response(
            data={
                'transaction_id': transaction_id,
                'feedback_count': len(feedback_list),
                'feedback': [f.to_dict() for f in feedback_list]
            }
        )
        
    except Exception as e:
        print(f"❌ Error retrieving transaction feedback: {e}")
        return error_response(
            message="Failed to retrieve transaction feedback",
            errors={"error": str(e)}
        )


@feedback_bp.route('/feedback/unapplied', methods=['GET'])
def get_unapplied_feedback():
    """
    Get feedback that hasn't been applied to model training
    
    Query Parameters:
    - limit: Maximum number of records (optional)
    
    Response:
    {
        "success": true,
        "data": {
            "unapplied_count": 15,
            "feedback": [...]
        }
    }
    """
    try:
        limit = request.args.get('limit', type=int)
        
        feedback_list = FeedbackService.get_unapplied_feedback(limit=limit)
        
        return success_response(
            data={
                'unapplied_count': len(feedback_list),
                'feedback': [f.to_dict() for f in feedback_list]
            }
        )
        
    except Exception as e:
        print(f"❌ Error retrieving unapplied feedback: {e}")
        return error_response(
            message="Failed to retrieve unapplied feedback",
            errors={"error": str(e)}
        )


@feedback_bp.route('/feedback/user/<user_id>', methods=['GET'])
def get_user_feedback(user_id):
    """
    Get feedback submitted by a specific user
    
    Query Parameters:
    - limit: Maximum number of records (default: 50)
    - offset: Offset for pagination (default: 0)
    
    Response:
    {
        "success": true,
        "data": {
            "user_id": "user123",
            "total": 100,
            "limit": 50,
            "offset": 0,
            "feedback": [...]
        }
    }
    """
    try:
        limit = request.args.get('limit', default=50, type=int)
        offset = request.args.get('offset', default=0, type=int)
        
        result = FeedbackService.get_user_feedback(user_id, limit=limit, offset=offset)
        
        return success_response(
            data={
                'user_id': user_id,
                'total': result['total'],
                'limit': result['limit'],
                'offset': result['offset'],
                'feedback': [f.to_dict() for f in result['feedback']]
            }
        )
        
    except Exception as e:
        print(f"❌ Error retrieving user feedback: {e}")
        return error_response(
            message="Failed to retrieve user feedback",
            errors={"error": str(e)}
        )


@feedback_bp.route('/feedback/stats', methods=['GET'])
def get_feedback_stats():
    """
    Get statistics about feedback
    
    Response:
    {
        "success": true,
        "data": {
            "total_feedback": 150,
            "applied": 120,
            "unapplied": 30,
            "most_corrected_categories": [...]
        }
    }
    """
    try:
        stats = FeedbackService.get_feedback_stats()
        
        return success_response(data=stats)
        
    except Exception as e:
        print(f"❌ Error retrieving feedback stats: {e}")
        return error_response(
            message="Failed to retrieve feedback statistics",
            errors={"error": str(e)}
        )
