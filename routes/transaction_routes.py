from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.transaction import Transaction
from datetime import datetime
from sqlalchemy import func, extract

transaction_bp = Blueprint('transactions', __name__, url_prefix='/api/transactions')

@transaction_bp.route('/', methods=['POST'])
@jwt_required()
def add_transaction():
    """
    Add a new transaction
    
    Expected JSON:
    {
        "type": "income" or "expense",
        "amount": 100.50,
        "category": "Salary",
        "mood": "happy",
        "description": "Monthly salary",
        "date": "2025-01-15T10:30:00" (optional)
    }
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['type', 'amount', 'category', 'mood']
        if not data or not all(k in data for k in required_fields):
            return jsonify({'error': f'Missing required fields: {", ".join(required_fields)}'}), 400
        
        # Validate type
        if data['type'] not in ['income', 'expense']:
            return jsonify({'error': 'Type must be "income" or "expense"'}), 400
        
        # Validate mood
        if data['mood'] not in ['happy', 'neutral', 'sad']:
            return jsonify({'error': 'Mood must be "happy", "neutral", or "sad"'}), 400
        
        # Validate amount
        try:
            amount = float(data['amount'])
            if amount <= 0:
                return jsonify({'error': 'Amount must be positive'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid amount format'}), 400
        
        # Parse date if provided
        transaction_date = None
        if 'date' in data and data['date']:
            try:
                transaction_date = datetime.fromisoformat(data['date'].replace('Z', '+00:00'))
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use ISO format'}), 400
        
        # Create transaction
        new_transaction = Transaction(
            user_id=current_user_id,
            type=data['type'],
            amount=amount,
            category=data['category'],
            mood=data['mood'],
            description=data.get('description'),
            date=transaction_date
        )
        
        db.session.add(new_transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Transaction added successfully',
            'transaction': new_transaction.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to add transaction: {str(e)}'}), 500

@transaction_bp.route('/', methods=['GET'])
@jwt_required()
def get_transactions():
    """
    Get all transactions for current user with optional filters
    
    Query parameters:
    - type: income/expense
    - category: specific category
    - mood: happy/neutral/sad
    - start_date: filter from date (ISO format)
    - end_date: filter to date (ISO format)
    - limit: number of results (default: 100)
    - offset: pagination offset (default: 0)
    """
    try:
        current_user_id = get_jwt_identity()
        
        # Start query
        query = Transaction.query.filter_by(user_id=current_user_id)
        
        # Apply filters
        if request.args.get('type'):
            query = query.filter_by(type=request.args.get('type'))
        
        if request.args.get('category'):
            query = query.filter_by(category=request.args.get('category'))
        
        if request.args.get('mood'):
            query = query.filter_by(mood=request.args.get('mood'))
        
        if request.args.get('start_date'):
            start_date = datetime.fromisoformat(request.args.get('start_date'))
            query = query.filter(Transaction.date >= start_date)
        
        if request.args.get('end_date'):
            end_date = datetime.fromisoformat(request.args.get('end_date'))
            query = query.filter(Transaction.date <= end_date)
        
        # Pagination
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        # Order by date (most recent first)
        transactions = query.order_by(Transaction.date.desc()).limit(limit).offset(offset).all()
        
        return jsonify({
            'transactions': [t.to_dict() for t in transactions],
            'count': len(transactions),
            'total': query.count()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get transactions: {str(e)}'}), 500

@transaction_bp.route('/<int:transaction_id>', methods=['GET'])
@jwt_required()
def get_transaction(transaction_id):
    """Get a specific transaction by ID"""
    try:
        current_user_id = get_jwt_identity()
        transaction = Transaction.query.filter_by(id=transaction_id, user_id=current_user_id).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        return jsonify({
            'transaction': transaction.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get transaction: {str(e)}'}), 500

@transaction_bp.route('/<int:transaction_id>', methods=['PUT'])
@jwt_required()
def update_transaction(transaction_id):
    """Update a transaction"""
    try:
        current_user_id = get_jwt_identity()
        transaction = Transaction.query.filter_by(id=transaction_id, user_id=current_user_id).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'type' in data and data['type'] in ['income', 'expense']:
            transaction.type = data['type']
        
        if 'amount' in data:
            amount = float(data['amount'])
            if amount > 0:
                transaction.amount = amount
        
        if 'category' in data:
            transaction.category = data['category']
        
        if 'mood' in data and data['mood'] in ['happy', 'neutral', 'sad']:
            transaction.mood = data['mood']
        
        if 'description' in data:
            transaction.description = data['description']
        
        if 'date' in data:
            transaction.date = datetime.fromisoformat(data['date'].replace('Z', '+00:00'))
        
        db.session.commit()
        
        return jsonify({
            'message': 'Transaction updated successfully',
            'transaction': transaction.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update transaction: {str(e)}'}), 500

@transaction_bp.route('/<int:transaction_id>', methods=['DELETE'])
@jwt_required()
def delete_transaction(transaction_id):
    """Delete a transaction"""
    try:
        current_user_id = get_jwt_identity()
        transaction = Transaction.query.filter_by(id=transaction_id, user_id=current_user_id).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        db.session.delete(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Transaction deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete transaction: {str(e)}'}), 500

@transaction_bp.route('/categories', methods=['GET'])
def get_categories():
    """
    Get available categories by type
    
    Query parameter:
    - type: income/expense
    """
    transaction_type = request.args.get('type', 'expense')
    categories = Transaction.get_categories_by_type(transaction_type)
    
    return jsonify({
        'type': transaction_type,
        'categories': categories
    }), 200

@transaction_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_statistics():
    """
    Get transaction statistics for current user
    
    Query parameters:
    - month: specific month (1-12)
    - year: specific year
    """
    try:
        current_user_id = get_jwt_identity()
        
        # Start query
        query = Transaction.query.filter_by(user_id=current_user_id)
        
        # Filter by month/year if provided
        if request.args.get('month') and request.args.get('year'):
            month = int(request.args.get('month'))
            year = int(request.args.get('year'))
            query = query.filter(
                extract('month', Transaction.date) == month,
                extract('year', Transaction.date) == year
            )
        
        transactions = query.all()
        
        # Calculate statistics
        total_income = sum(t.amount for t in transactions if t.type == 'income')
        total_expenses = sum(t.amount for t in transactions if t.type == 'expense')
        balance = total_income - total_expenses
        
        # Category breakdown
        category_stats = db.session.query(
            Transaction.category,
            Transaction.type,
            func.sum(Transaction.amount).label('total'),
            func.count(Transaction.id).label('count')
        ).filter_by(user_id=current_user_id).group_by(
            Transaction.category, Transaction.type
        ).all()
        
        # Mood breakdown
        mood_stats = db.session.query(
            Transaction.mood,
            func.count(Transaction.id).label('count'),
            func.avg(Transaction.amount).label('avg_amount')
        ).filter_by(user_id=current_user_id).group_by(Transaction.mood).all()
        
        return jsonify({
            'total_income': float(total_income),
            'total_expenses': float(total_expenses),
            'balance': float(balance),
            'transaction_count': len(transactions),
            'categories': [
                {
                    'category': cat,
                    'type': typ,
                    'total': float(total),
                    'count': count
                } for cat, typ, total, count in category_stats
            ],
            'moods': [
                {
                    'mood': mood,
                    'count': count,
                    'avg_amount': float(avg_amount)
                } for mood, count, avg_amount in mood_stats
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get statistics: {str(e)}'}), 500