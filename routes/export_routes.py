from flask import Blueprint, jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.transaction import Transaction
from models.user import User
import csv
from io import StringIO
from datetime import datetime

export_bp = Blueprint('export', __name__, url_prefix='/api/export')

@export_bp.route('/csv', methods=['GET'])
@jwt_required()
def export_transactions_csv():
    """
    Export user's transactions to CSV format for ML analysis
    
    Returns:
        CSV file with all transaction data and engineered features
    """
    try:
        # Get current user
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get all transactions
        transactions = Transaction.query.filter_by(user_id=current_user_id).order_by(Transaction.date).all()
        
        if not transactions:
            return jsonify({'error': 'No transactions found'}), 404
        
        # Create CSV in memory
        si = StringIO()
        writer = csv.writer(si)
        
        # Write header with features for ML
        writer.writerow([
            'transaction_id',
            'user_id',
            'type',
            'amount',
            'category',
            'mood',
            'date',
            'created_at',
            'day_of_week',  # 0=Monday, 6=Sunday
            'is_weekend',
            'hour',
            'month',
            'year',
            'description'
        ])
        
        # Write transaction data with engineered features
        for trans in transactions:
            # Feature engineering
            day_of_week = trans.date.weekday()  # 0=Monday, 6=Sunday
            is_weekend = 1 if day_of_week >= 5 else 0
            hour = trans.date.hour
            month = trans.date.month
            year = trans.date.year
            
            writer.writerow([
                trans.id,
                trans.user_id,
                trans.type,
                trans.amount,
                trans.category,
                trans.mood,
                trans.date.isoformat(),
                trans.created_at.isoformat() if trans.created_at else '',
                day_of_week,
                is_weekend,
                hour,
                month,
                year,
                trans.description or ''
            ])
        
        # Create response
        output = make_response(si.getvalue())
        output.headers['Content-Disposition'] = f'attachment; filename=finly_transactions_{datetime.now().strftime("%Y%m%d")}.csv'
        output.headers['Content-type'] = 'text/csv'
        
        return output
        
    except Exception as e:
        return jsonify({'error': f'Export failed: {str(e)}'}), 500

@export_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_dataset_stats():
    """
    Get statistics about the dataset for ML analysis
    
    Returns:
        JSON with dataset statistics
    """
    try:
        current_user_id = int(get_jwt_identity())
        transactions = Transaction.query.filter_by(user_id=current_user_id).all()
        
        if not transactions:
            return jsonify({'error': 'No transactions found'}), 404
        
        # Calculate statistics
        total_transactions = len(transactions)
        income_count = sum(1 for t in transactions if t.type == 'income')
        expense_count = sum(1 for t in transactions if t.type == 'expense')
        
        # Category distribution
        categories = {}
        for t in transactions:
            categories[t.category] = categories.get(t.category, 0) + 1
        
        # Mood distribution
        moods = {}
        for t in transactions:
            moods[t.mood] = moods.get(t.mood, 0) + 1
        
        # Date range
        dates = [t.date for t in transactions]
        date_range = {
            'start': min(dates).isoformat(),
            'end': max(dates).isoformat(),
            'days': (max(dates) - min(dates)).days
        }
        
        return jsonify({
            'total_transactions': total_transactions,
            'income_transactions': income_count,
            'expense_transactions': expense_count,
            'unique_categories': len(categories),
            'category_distribution': categories,
            'mood_distribution': moods,
            'date_range': date_range,
            'ready_for_ml': total_transactions >= 10
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get stats: {str(e)}'}), 500