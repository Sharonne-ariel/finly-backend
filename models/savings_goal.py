from database import db
from datetime import datetime

class SavingsGoal(db.Model):
    """Savings goal model for monthly targets"""
    
    __tablename__ = 'savings_goals'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Goal details
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, default=0.0)
    
    # Period
    month = db.Column(db.Integer, nullable=False)  # 1-12
    year = db.Column(db.Integer, nullable=False)
    
    # Status
    is_completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Dates
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint('target_amount > 0', name='check_positive_target'),
        db.CheckConstraint('current_amount >= 0', name='check_positive_current'),
        db.CheckConstraint('month >= 1 AND month <= 12', name='check_valid_month'),
        db.UniqueConstraint('user_id', 'month', 'year', 'title', name='unique_goal_per_month'),
    )
    
    def __init__(self, user_id, title, target_amount, month=None, year=None, description=None):
        """
        Initialize a new savings goal
        
        Args:
            user_id: User ID
            title: Goal title
            target_amount: Target amount
            month: Month (default: current month)
            year: Year (default: current year)
            description: Optional description
        """
        now = datetime.utcnow()
        self.user_id = user_id
        self.title = title
        self.target_amount = abs(float(target_amount))
        self.month = month if month else now.month
        self.year = year if year else now.year
        self.description = description
        self.current_amount = 0.0
    
    def update_progress(self, amount):
        """
        Update progress towards goal
        
        Args:
            amount: Amount to add
        """
        self.current_amount += float(amount)
        
        # Check if goal is reached
        if self.current_amount >= self.target_amount and not self.is_completed:
            self.is_completed = True
            self.completed_at = datetime.utcnow()
    
    def get_progress_percentage(self):
        """
        Calculate progress percentage
        
        Returns:
            float: Percentage (0-100+)
        """
        if self.target_amount == 0:
            return 0.0
        return min((self.current_amount / self.target_amount) * 100, 100.0)
    
    def to_dict(self):
        """
        Convert goal to dictionary
        
        Returns:
            dict: Goal representation
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'target_amount': float(self.target_amount),
            'current_amount': float(self.current_amount),
            'progress_percentage': self.get_progress_percentage(),
            'month': self.month,
            'year': self.year,
            'is_completed': self.is_completed,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<SavingsGoal {self.title} - ${self.current_amount}/{self.target_amount}>'