
from flask import Flask, jsonify
from flask_cors import CORS

from app.config import Config
from app.db import db, init_db
from app.routes import predict_bp, feedback_bp, retrain_bp, insights_bp, health_bp, transaction_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    
    app.config.from_object(config_class)
    
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    db.init_app(app)
    
    app.register_blueprint(predict_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(retrain_bp)
    app.register_blueprint(insights_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(transaction_bp)
    
    register_error_handlers(app)
    
    with app.app_context():
        init_db(app)
    
    print("✅ Flask app created successfully")
    print(f"📊 Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"🤖 Model version: {app.config['MODEL_VERSION']}")
    
    return app

def register_error_handlers(app):
    
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({
            'success': False,
            'message': 'Resource not found',
            'errors': {
                'url': 'The requested URL was not found on the server'
            }
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Internal server error',
            'errors': {
                'error': 'An unexpected error occurred'
            }
        }), 500
    
    @app.errorhandler(400)
    def bad_request_error(error):
        return jsonify({
            'success': False,
            'message': 'Bad request',
            'errors': {
                'error': str(error)
            }
        }), 400
    
    @app.errorhandler(405)
    def method_not_allowed_error(error):
        return jsonify({
            'success': False,
            'message': 'Method not allowed',
            'errors': {
                'method': 'The method is not allowed for the requested URL'
            }
        }), 405
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        db.session.rollback()
        print(f"❌ Unhandled exception: {error}")
        
        return jsonify({
            'success': False,
            'message': 'An error occurred',
            'errors': {
                'error': str(error)
            }
        }), 500

app = create_app()

def main():
    import os
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    port = int(os.environ.get('FLASK_PORT', 5003))
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug_mode,
        use_reloader=False
    )

if __name__ == '__main__':
    main()
