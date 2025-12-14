from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()

def init_db(app):
    """
    Initialize the database and create tables
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    jwt.init_app(app)
    
    with app.app_context():
        # Import all models here so SQLAlchemy knows about them
        from models.user import User
        from models.transaction import Transaction
        from models.savings_goal import SavingsGoal
        
        # Create all tables
        db.create_all()
        print("✅ Database initialized successfully!")
        
def reset_db(app):
    """
    Completely reset the database (WARNING: deletes all data!)
    
    Args:
        app: Flask application instance
    """
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("⚠️  Database reset!")