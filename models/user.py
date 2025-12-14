from database import db
from datetime import datetime
import bcrypt

class User(db.Model):
    """User model for Finly"""
    
    __tablename__ = 'users'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # User preferences
    dark_mode = db.Column(db.Boolean, default=False)
    notifications_enabled = db.Column(db.Boolean, default=True)
    onboarding_completed = db.Column(db.Boolean, default=False)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    savings_goals = db.relationship('SavingsGoal', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __init__(self, name, email, password):
        """
        Initialize a new user with hashed password
        
        Args:
            name: User's full name
            email: Unique email
            password: Plain text password (will be hashed automatically)
        """
        self.name = name
        self.email = email.lower()  # Always lowercase
        self.password = self.hash_password(password)
    
    @staticmethod
    def hash_password(password):
        """
        Hash a password using bcrypt
        
        Args:
            password: Plain text password
            
        Returns:
            str: Hashed password
        """
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """
        Check if password matches the stored hash
        
        Args:
            password: Password to verify
            
        Returns:
            bool: True if password is correct
        """
        return bcrypt.checkpw(password.encode('utf-8'), self.password.encode('utf-8'))
    
    def to_dict(self, include_stats=False):
        """
        Convert user to dictionary (without password!)
        
        Args:
            include_stats: If True, include financial statistics
            
        Returns:
            dict: User representation
        """
        user_dict = {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'dark_mode': self.dark_mode,
            'notifications_enabled': self.notifications_enabled,
            'onboarding_completed': self.onboarding_completed
        }
        
        if include_stats:
            # Calculate statistics
            total_income = sum(t.amount for t in self.transactions if t.type == 'income')
            total_expenses = sum(t.amount for t in self.transactions if t.type == 'expense')
            balance = total_income - total_expenses
            
            user_dict['stats'] = {
                'total_income': float(total_income),
                'total_expenses': float(total_expenses),
                'balance': float(balance),
                'transaction_count': self.transactions.count(),
                'goals_count': self.savings_goals.count()
            }
        
        return user_dict
    
    def __repr__(self):
        return f'<User {self.email}>'