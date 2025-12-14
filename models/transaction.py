from database import db
from datetime import datetime

class Transaction(db.Model):
    """Transaction model for income and expenses"""
    
    __tablename__ = 'transactions'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Transaction type
    type = db.Column(db.Enum('income', 'expense', name='transaction_type'), nullable=False)
    
    # Financial details
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200), nullable=True)
    
    # Associated mood
    mood = db.Column(db.Enum('happy', 'neutral', 'sad', name='mood_type'), nullable=False)
    
    # Dates
    date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint('amount > 0', name='check_positive_amount'),
    )
    
    def __init__(self, user_id, type, amount, category, mood, description=None, date=None):
        """
        Initialize a new transaction
        
        Args:
            user_id: User ID
            type: 'income' or 'expense'
            amount: Amount (positive)
            category: Transaction category
            mood: 'happy', 'neutral', or 'sad'
            description: Optional description
            date: Transaction date (default: now)
        """
        self.user_id = user_id
        self.type = type
        self.amount = abs(float(amount))  # Always positive
        self.category = category
        self.mood = mood
        self.description = description
        self.date = date if date else datetime.utcnow()
    
    def to_dict(self):
        """
        Convert transaction to dictionary
        
        Returns:
            dict: Transaction representation
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'amount': float(self.amount),
            'category': self.category,
            'description': self.description,
            'mood': self.mood,
            'date': self.date.isoformat(),
            'created_at': self.created_at.isoformat()
        }
    
    @staticmethod
    def get_categories_by_type(transaction_type):
        """
        Return suggested categories based on transaction type
        
        Args:
            transaction_type: 'income' or 'expense'
            
        Returns:
            list: List of categories
        """
        if transaction_type == 'income':
            return [
                'Salary',
                'Freelance',
                'Investments',
                'Sale',
                'Gift',
                'Bonus',
                'Other'
            ]
        else:  # expense
            return [
                'Food',
                'Transportation',
                'Housing',
                'Healthcare',
                'Entertainment',
                'Shopping',
                'Subscriptions',
                'Education',
                'Gifts',
                'Other'
            ]
    
    def __repr__(self):
        return f'<Transaction {self.type} ${self.amount} - {self.category}>'