"""
Database initialization and configuration
"""

from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance
db = SQLAlchemy()


def init_db(app=None):
    """
    Initialize database tables (call within app context)
    
    Args:
        app: Flask application instance (optional, for compatibility)
    """
    # Import models to register them
    from app import models
    
    # Create all tables
    db.create_all()
    
    print("✅ Database tables initialized successfully")


def reset_db(app):
    """
    Drop and recreate all database tables
    WARNING: This will delete all data!
    
    Args:
        app: Flask application instance
    """
    with app.app_context():
        from app import models
        
        db.drop_all()
        db.create_all()
        
        print("⚠️  Database reset complete - all data deleted")
