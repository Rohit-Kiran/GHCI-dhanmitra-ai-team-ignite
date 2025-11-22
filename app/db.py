
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app=None):
    from app import models
    
    db.create_all()
    
    print("✅ Database tables initialized successfully")

def reset_db(app):
    with app.app_context():
        from app import models
        
        db.drop_all()
        db.create_all()
        
        print("⚠️  Database reset complete - all data deleted")
