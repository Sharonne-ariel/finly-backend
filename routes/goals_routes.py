from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.savings_goal import SavingsGoal
from datetime import datetime

goals_bp = Blueprint('goals', __name__, url_prefix='/api/goals')

@goals_bp.route('/', methods=['POST'])
@jwt_required()
def create_goal():
    """
    Create a new savings goal
    
    Expected JSON:
    {
        "title": "Vacation Fund",
        "target_amount": 1000.00,
        "month": 6,
        "year": 2025,
        "description": "Summer vacation savings"
    }
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        if not data or 'title' not in data or 'target_amount' not in data:
            return jsonify({'error': 'Missing required fields: title, target_amount'}), 400
        
        # Validate target amount
        try:
            target_amount = float(data['target_amount'])
            if target_amount <= 0:
                return jsonify({'error': 'Target amount must be positive'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid target amount format'}), 400
        
        # Validate month if provided
        month = data.get('month')
        if month and (month < 1 or month > 12):
            return jsonify({'error': 'Month must be between 1 and 12'}), 400
        
        # Create goal
        new_goal = SavingsGoal(
            user_id=current_user_id,
            title=data['title'],
            target_amount=target_amount,
            month=month,
            year=data.get('year'),
            description=data.get('description')
        )
        
        db.session.add(new_goal)
        db.session.commit()
        
        return jsonify({
            'message': 'Savings goal created successfully',
            'goal': new_goal.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create goal: {str(e)}'}), 500

@goals_bp.route('/', methods=['GET'])
@jwt_required()
def get_goals():
    """
    Get all savings goals for current user
    
    Query parameters:
    - month: filter by month
    - year: filter by year
    - completed: true/false to filter by completion status
    """
    try:
        current_user_id = get_jwt_identity()
        
        # Start query
        query = SavingsGoal.query.filter_by(user_id=current_user_id)
        
        # Apply filters
        if request.args.get('month'):
            query = query.filter_by(month=int(request.args.get('month')))
        
        if request.args.get('year'):
            query = query.filter_by(year=int(request.args.get('year')))
        
        if request.args.get('completed'):
            is_completed = request.args.get('completed').lower() == 'true'
            query = query.filter_by(is_completed=is_completed)
        
        # Order by creation date
        goals = query.order_by(SavingsGoal.created_at.desc()).all()
        
        return jsonify({
            'goals': [g.to_dict() for g in goals],
            'count': len(goals)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get goals: {str(e)}'}), 500

@goals_bp.route('/current', methods=['GET'])
@jwt_required()
def get_current_month_goals():
    """Get goals for the current month"""
    try:
        current_user_id = get_jwt_identity()
        now = datetime.utcnow()
        
        goals = SavingsGoal.query.filter_by(
            user_id=current_user_id,
            month=now.month,
            year=now.year
        ).all()
        
        return jsonify({
            'goals': [g.to_dict() for g in goals],
            'month': now.month,
            'year': now.year,
            'count': len(goals)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get current goals: {str(e)}'}), 500

@goals_bp.route('/<int:goal_id>', methods=['GET'])
@jwt_required()
def get_goal(goal_id):
    """Get a specific goal by ID"""
    try:
        current_user_id = get_jwt_identity()
        goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user_id).first()
        
        if not goal:
            return jsonify({'error': 'Goal not found'}), 404
        
        return jsonify({
            'goal': goal.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get goal: {str(e)}'}), 500

@goals_bp.route('/<int:goal_id>', methods=['PUT'])
@jwt_required()
def update_goal(goal_id):
    """
    Update a savings goal
    
    Expected JSON (all fields optional):
    {
        "title": "Updated title",
        "target_amount": 1500.00,
        "description": "Updated description"
    }
    """
    try:
        current_user_id = get_jwt_identity()
        goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user_id).first()
        
        if not goal:
            return jsonify({'error': 'Goal not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'title' in data:
            goal.title = data['title']
        
        if 'target_amount' in data:
            target_amount = float(data['target_amount'])
            if target_amount > 0:
                goal.target_amount = target_amount
                # Recheck completion status
                if goal.current_amount >= goal.target_amount and not goal.is_completed:
                    goal.is_completed = True
                    goal.completed_at = datetime.utcnow()
        
        if 'description' in data:
            goal.description = data['description']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Goal updated successfully',
            'goal': goal.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update goal: {str(e)}'}), 500

@goals_bp.route('/<int:goal_id>/add-progress', methods=['POST'])
@jwt_required()
def add_progress(goal_id):
    """
    Add progress to a savings goal
    
    Expected JSON:
    {
        "amount": 100.00
    }
    """
    try:
        current_user_id = get_jwt_identity()
        goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user_id).first()
        
        if not goal:
            return jsonify({'error': 'Goal not found'}), 404
        
        data = request.get_json()
        
        if 'amount' not in data:
            return jsonify({'error': 'Missing required field: amount'}), 400
        
        try:
            amount = float(data['amount'])
            if amount <= 0:
                return jsonify({'error': 'Amount must be positive'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid amount format'}), 400
        
        # Update progress
        goal.update_progress(amount)
        db.session.commit()
        
        return jsonify({
            'message': 'Progress added successfully',
            'goal': goal.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to add progress: {str(e)}'}), 500

@goals_bp.route('/<int:goal_id>', methods=['DELETE'])
@jwt_required()
def delete_goal(goal_id):
    """Delete a savings goal"""
    try:
        current_user_id = get_jwt_identity()
        goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user_id).first()
        
        if not goal:
            return jsonify({'error': 'Goal not found'}), 404
        
        db.session.delete(goal)
        db.session.commit()
        
        return jsonify({
            'message': 'Goal deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete goal: {str(e)}'}), 500