
from flask import Blueprint, request, jsonify

from app.services import RetrainService
from app.utils import success_response, error_response, validation_error_response, unauthorized_response
from app.config import Config

retrain_bp = Blueprint('retrain', __name__, url_prefix='/api')

def verify_admin_key():
    api_key = request.headers.get('X-API-Key')
    
    if not api_key:
        return False
    
    return api_key == Config.ADMIN_API_KEY

@retrain_bp.route('/retrain', methods=['POST'])
def retrain_model():
    if not verify_admin_key():
        return unauthorized_response(message="Invalid or missing API key")
    
    try:
        data = request.get_json() or {}
        
        min_feedback_count = data.get('min_feedback_count', 10)
        include_feedback = data.get('include_feedback', True)
        
        if not isinstance(min_feedback_count, int) or min_feedback_count < 1:
            return validation_error_response({
                "min_feedback_count": "Must be a positive integer"
            })
        
        if not isinstance(include_feedback, bool):
            return validation_error_response({
                "include_feedback": "Must be a boolean"
            })
        
        print(f"🔄 Retraining request received...")
        result = RetrainService.retrain_model(
            include_feedback=include_feedback,
            min_feedback_count=min_feedback_count
        )
        
        return success_response(
            data=result,
            message="Model retrained successfully"
        )
        
    except ValueError as e:
        return validation_error_response({"error": str(e)})
    except Exception as e:
        print(f"❌ Retraining error: {e}")
        return error_response(
            message="Failed to retrain model",
            errors={"error": str(e)}
        )

@retrain_bp.route('/retrain/history', methods=['GET'])
def get_training_history():
    try:
        limit = request.args.get('limit', default=10, type=int)
        
        if limit < 1 or limit > 100:
            return validation_error_response({
                "limit": "Must be between 1 and 100"
            })
        
        history = RetrainService.get_training_history(limit=limit)
        
        return success_response(
            data={
                'history': [log.to_dict() for log in history]
            }
        )
        
    except Exception as e:
        print(f"❌ Error retrieving training history: {e}")
        return error_response(
            message="Failed to retrieve training history",
            errors={"error": str(e)}
        )

@retrain_bp.route('/retrain/latest', methods=['GET'])
def get_latest_model():
    try:
        model_info = RetrainService.get_latest_model_info()
        
        return success_response(data=model_info)
        
    except Exception as e:
        print(f"❌ Error retrieving latest model info: {e}")
        return error_response(
            message="Failed to retrieve latest model information",
            errors={"error": str(e)}
        )
