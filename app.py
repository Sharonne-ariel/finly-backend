from flask import Flask, jsonify
from flask_cors import CORS
from config import config
from database import init_db
import os
from routes.export_routes import export_bp

# Import blueprints
from routes.auth_routes import auth_bp
from routes.transaction_routes import transaction_bp
from routes.goals_routes import goals_bp
from routes.insights_routes import insights_bp

def create_app(config_name='development'):
    """
    Application factory pattern
    
    Args:
        config_name: Configuration to use (development, production, testing)
    
    Returns:
        Flask app instance
    """
    # Initialize Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Enable CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "expose_headers": ["Content-Type", "Authorization"],
            "supports_credentials": True,
            "max_age": 3600
        }
    })
    
    # Initialize database
    init_db(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(transaction_bp)
    app.register_blueprint(goals_bp)
    app.register_blueprint(insights_bp)
    app.register_blueprint(export_bp)
    
    # Health check endpoint
    @app.route('/')
    def index():
        return jsonify({
            'app': 'Finly API',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'auth': '/api/auth',
                'transactions': '/api/transactions',
                'goals': '/api/goals',
                'insights': '/api/insights'
            }
        }), 200
    
    @app.route('/health')
    def health_check():
        """Health check endpoint for monitoring"""
        return jsonify({
            'status': 'healthy',
            'database': 'connected'
        }), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Endpoint not found',
            'message': 'The requested URL was not found on the server.'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred. Please try again later.'
        }), 500
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'error': 'Unauthorized',
            'message': 'Authentication required. Please provide valid credentials.'
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'Forbidden',
            'message': 'You do not have permission to access this resource.'
        }), 403
    
    # JWT error handlers
    @app.errorhandler(422)
    def jwt_invalid(error):
        return jsonify({
            'error': 'Invalid token',
            'message': 'The provided token is invalid or expired.'
        }), 422
    
    return app

if __name__ == '__main__':
    # Get environment
    env = os.getenv('FLASK_ENV', 'development')
    
    # Create app
    app = create_app(env)
    
    # Run app
    print("=" * 50)
    print("🚀 Finly Backend Server Starting...")
    print("=" * 50)
    print(f"Environment: {env}")
    print(f"Database: {app.config['DB_NAME']}")
    print(f"Running on: http://127.0.0.1:5000")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=app.config['DEBUG']
    )