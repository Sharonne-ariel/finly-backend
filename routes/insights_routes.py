from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.transaction import Transaction
from models.savings_goal import SavingsGoal
from services.ai_service import AIService
from datetime import datetime

insights_bp = Blueprint('insights', __name__, url_prefix='/api/insights')

@insights_bp.route('/financial-health', methods=['GET'])
@jwt_required()
def get_financial_health():
    """
    Calculate financial health score (0-100)
    Based on: income vs expenses, savings rate, mood patterns
    """
    try:
        # FIXED: convert string identity to int
        current_user_id = int(get_jwt_identity())
        
        # Get all transactions
        transactions = Transaction.query.filter_by(user_id=current_user_id).all()
        
        if not transactions:
            return jsonify({
                'score': 0,
                'level': 'No Data',
                'message': 'Add transactions to see your financial health score'
            }), 200
        
        # Calculate health score
        health_data = AIService.calculate_financial_health(transactions)
        
        return jsonify(health_data), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to calculate health score: {str(e)}'}), 500

@insights_bp.route('/recommendations', methods=['GET'])
@jwt_required()
def get_recommendations():
    """
    Get personalized AI recommendations based on spending patterns
    """
    try:
        # FIXED: convert string identity to int
        current_user_id = int(get_jwt_identity())
        
        # Get transactions and goals
        transactions = Transaction.query.filter_by(user_id=current_user_id).all()
        goals = SavingsGoal.query.filter_by(user_id=current_user_id).all()
        
        if not transactions:
            return jsonify({
                'recommendations': [
                    {
                        'type': 'info',
                        'title': 'Get Started',
                        'message': 'Start by adding your first transaction to get personalized insights!'
                    }
                ]
            }), 200
        
        # Generate recommendations
        recommendations = AIService.generate_recommendations(transactions, goals)
        
        return jsonify({
            'recommendations': recommendations,
            'count': len(recommendations)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to generate recommendations: {str(e)}'}), 500

@insights_bp.route('/mood-correlation', methods=['GET'])
@jwt_required()
def get_mood_correlation():
    """
    Analyze correlation between mood and spending patterns
    """
    try:
        # FIXED: convert string identity to int
        current_user_id = int(get_jwt_identity())
        
        transactions = Transaction.query.filter_by(user_id=current_user_id).all()
        
        if not transactions:
            return jsonify({
                'message': 'No data available for mood analysis'
            }), 200
        
        # Analyze mood patterns
        mood_analysis = AIService.analyze_mood_spending(transactions)
        
        return jsonify(mood_analysis), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to analyze mood: {str(e)}'}), 500

@insights_bp.route('/spending-prediction', methods=['GET'])
@jwt_required()
def predict_spending():
    """
    Predict next month's spending based on historical data
    
    Query parameters:
    - month: target month (1-12, default: next month)
    - year: target year (default: current/next year)
    """
    try:
        # FIXED: convert string identity to int
        current_user_id = int(get_jwt_identity())
        
        transactions = Transaction.query.filter_by(user_id=current_user_id).all()
        
        if len(transactions) < 5:
            return jsonify({
                'message': 'Need at least 5 transactions for predictions',
                'available_transactions': len(transactions)
            }), 200
        
        # Get target month/year
        now = datetime.utcnow()
        target_month = int(request.args.get('month', (now.month % 12) + 1))
        target_year = int(request.args.get('year', now.year if now.month < 12 else now.year + 1))
        
        # Generate predictions
        predictions = AIService.predict_future_spending(transactions, target_month, target_year)
        
        return jsonify(predictions), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to predict spending: {str(e)}'}), 500

@insights_bp.route('/category-insights', methods=['GET'])
@jwt_required()
def get_category_insights():
    """
    Get insights about spending by category
    """
    try:
        # FIXED: convert string identity to int
        current_user_id = int(get_jwt_identity())
        
        transactions = Transaction.query.filter_by(user_id=current_user_id).all()
        
        if not transactions:
            return jsonify({
                'message': 'No transactions available'
            }), 200
        
        # Analyze categories
        category_data = AIService.analyze_categories(transactions)
        
        return jsonify(category_data), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to analyze categories: {str(e)}'}), 500

@insights_bp.route('/monthly-comparison', methods=['GET'])
@jwt_required()
def compare_months():
    """
    Compare current month with previous months
    
    Query parameters:
    - months: number of months to compare (default: 3)
    """
    try:
        # FIXED: convert string identity to int
        current_user_id = int(get_jwt_identity())
        months_to_compare = int(request.args.get('months', 3))
        
        transactions = Transaction.query.filter_by(user_id=current_user_id).all()
        
        if not transactions:
            return jsonify({
                'message': 'No transactions available'
            }), 200
        
        # Compare months
        comparison = AIService.compare_monthly_trends(transactions, months_to_compare)
        
        return jsonify(comparison), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to compare months: {str(e)}'}), 500