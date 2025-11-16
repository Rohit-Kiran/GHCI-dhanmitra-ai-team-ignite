"""
Health Check Routes
System health and status monitoring
"""

from flask import Blueprint, jsonify
from datetime import datetime

from app.services import RetrainService
from app.config import Config
from app.utils import success_response


health_bp = Blueprint('health', __name__, url_prefix='/api')


@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    
    Response:
    {
        "success": true,
        "data": {
            "status": "healthy",
            "timestamp": "2024-01-15T10:30:00",
            "version": "1.0.0",
            "model": {
                "version": "v1.2.3",
                "status": "loaded"
            },
            "database": {
                "status": "connected"
            }
        }
    }
    """
    try:
        # Get model info
        model_info = RetrainService.get_latest_model_info()
        
        # Test database connection
        from app.db import db
        from sqlalchemy import text
        db.session.execute(text('SELECT 1'))
        db_status = "connected"
        
        return success_response(
            data={
                'status': 'healthy',
                'timestamp': datetime.utcnow().isoformat(),
                'version': '1.0.0',
                'model': {
                    'version': model_info.get('model_version', Config.MODEL_VERSION),
                    'status': 'loaded',
                    'trained_at': model_info.get('trained_at'),
                    'accuracy': model_info.get('accuracy'),
                    'f1_score': model_info.get('f1_score')
                },
                'database': {
                    'status': db_status
                }
            }
        )
        
    except Exception as e:
        print(f"⚠️  Health check warning: {e}")
        return jsonify({
            'success': False,
            'data': {
                'status': 'degraded',
                'timestamp': datetime.utcnow().isoformat(),
                'version': '1.0.0',
                'error': str(e)
            }
        }), 200  # Still return 200 so monitoring doesn't fail


@health_bp.route('/ping', methods=['GET'])
def ping():
    """
    Simple ping endpoint for basic uptime monitoring
    
    Response:
    {
        "success": true,
        "message": "pong"
    }
    """
    return success_response(message="pong")
