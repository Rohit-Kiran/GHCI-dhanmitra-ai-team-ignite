"""
Routes Package Initialization
"""

from app.routes.predict_routes import predict_bp
from app.routes.feedback_routes import feedback_bp
from app.routes.retrain_routes import retrain_bp
from app.routes.insights_routes import insights_bp
from app.routes.health_routes import health_bp
from app.routes.transaction_routes import transaction_bp

__all__ = [
    'predict_bp',
    'feedback_bp',
    'retrain_bp',
    'insights_bp',
    'health_bp',
    'transaction_bp'
]
