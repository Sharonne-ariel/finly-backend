from datetime import datetime, timedelta
from collections import defaultdict
import statistics

class AIService:
    """AI service for generating financial insights and recommendations"""
    
    @staticmethod
    def calculate_financial_health(transactions):
        """
        Calculate financial health score (0-100)
        
        Factors:
        - Income vs Expenses ratio (40%)
        - Savings rate (30%)
        - Mood patterns (20%)
        - Transaction consistency (10%)
        """
        if not transactions:
            return {'score': 0, 'level': 'No Data'}
        
        # Calculate totals
        total_income = sum(t.amount for t in transactions if t.type == 'income')
        total_expenses = sum(t.amount for t in transactions if t.type == 'expense')
        
        if total_income == 0:
            return {
                'score': 0,
                'level': 'Critical',
                'message': 'No income recorded. Start by adding your income sources.'
            }
        
        # Factor 1: Income vs Expenses (40 points)
        expense_ratio = total_expenses / total_income
        if expense_ratio < 0.5:
            income_score = 40
        elif expense_ratio < 0.7:
            income_score = 30
        elif expense_ratio < 0.9:
            income_score = 20
        else:
            income_score = 10
        
        # Factor 2: Savings rate (30 points)
        savings_rate = (total_income - total_expenses) / total_income
        if savings_rate > 0.3:
            savings_score = 30
        elif savings_rate > 0.2:
            savings_score = 20
        elif savings_rate > 0.1:
            savings_score = 10
        else:
            savings_score = 5
        
        # Factor 3: Mood patterns (20 points)
        happy_transactions = sum(1 for t in transactions if t.mood == 'happy')
        mood_ratio = happy_transactions / len(transactions)
        mood_score = int(mood_ratio * 20)
        
        # Factor 4: Transaction consistency (10 points)
        # More transactions = more awareness
        if len(transactions) > 30:
            consistency_score = 10
        elif len(transactions) > 15:
            consistency_score = 7
        elif len(transactions) > 5:
            consistency_score = 5
        else:
            consistency_score = 3
        
        # Calculate total score
        total_score = income_score + savings_score + mood_score + consistency_score
        
        # Determine level
        if total_score >= 80:
            level = 'Excellent'
        elif total_score >= 60:
            level = 'Good'
        elif total_score >= 40:
            level = 'Fair'
        else:
            level = 'Needs Improvement'
        
        return {
            'score': total_score,
            'level': level,
            'breakdown': {
                'income_vs_expenses': income_score,
                'savings_rate': savings_score,
                'mood_patterns': mood_score,
                'consistency': consistency_score
            },
            'metrics': {
                'total_income': float(total_income),
                'total_expenses': float(total_expenses),
                'savings': float(total_income - total_expenses),
                'savings_rate': round(savings_rate * 100, 2)
            }
        }
    
    @staticmethod
    def generate_recommendations(transactions, goals):
        """Generate personalized recommendations based on data"""
        recommendations = []
        
        if not transactions:
            return recommendations
        
        # Calculate basics
        total_income = sum(t.amount for t in transactions if t.type == 'income')
        total_expenses = sum(t.amount for t in transactions if t.type == 'expense')
        
        # Recommendation 1: High spending alert
        if total_expenses > total_income * 0.9:
            recommendations.append({
                'type': 'warning',
                'title': 'High Spending Alert',
                'message': f'Your expenses are {round((total_expenses/total_income)*100, 1)}% of your income. Consider reducing non-essential spending.',
                'priority': 'high'
            })
        
        # Recommendation 2: Category analysis
        expense_transactions = [t for t in transactions if t.type == 'expense']
        if expense_transactions:
            category_totals = defaultdict(float)
            for t in expense_transactions:
                category_totals[t.category] += t.amount
            
            # Find highest spending category
            top_category = max(category_totals.items(), key=lambda x: x[1])
            if top_category[1] > total_expenses * 0.3:
                recommendations.append({
                    'type': 'info',
                    'title': f'High {top_category[0]} Spending',
                    'message': f'${round(top_category[1], 2)} spent on {top_category[0]} ({round((top_category[1]/total_expenses)*100, 1)}% of expenses). Look for ways to optimize this category.',
                    'priority': 'medium'
                })
        
        # Recommendation 3: Savings opportunity
        if total_income > total_expenses:
            potential_savings = total_income - total_expenses
            recommendations.append({
                'type': 'success',
                'title': 'Great Savings!',
                'message': f'You saved ${round(potential_savings, 2)} this period! Consider setting a savings goal to stay motivated.',
                'priority': 'low'
            })
        
        # Recommendation 4: Mood-based spending
        sad_expenses = [t for t in transactions if t.mood == 'sad' and t.type == 'expense']
        if len(sad_expenses) > 5:
            avg_sad_spending = statistics.mean(t.amount for t in sad_expenses)
            recommendations.append({
                'type': 'insight',
                'title': 'Emotional Spending Pattern',
                'message': f'You tend to spend ${round(avg_sad_spending, 2)} on average when feeling sad. Being aware of this can help manage emotional spending.',
                'priority': 'medium'
            })
        
        # Recommendation 5: Goals progress
        if goals:
            incomplete_goals = [g for g in goals if not g.is_completed]
            if incomplete_goals:
                for goal in incomplete_goals[:2]:  # Top 2 goals
                    remaining = goal.target_amount - goal.current_amount
                    recommendations.append({
                        'type': 'goal',
                        'title': f'Goal: {goal.title}',
                        'message': f'${round(remaining, 2)} remaining to reach your goal. You\'re {round(goal.get_progress_percentage(), 1)}% there!',
                        'priority': 'medium'
                    })
        
        return recommendations
    
    @staticmethod
    def analyze_mood_spending(transactions):
        """Analyze correlation between mood and spending"""
        mood_data = {'happy': [], 'neutral': [], 'sad': []}
        
        for t in transactions:
            if t.type == 'expense':
                mood_data[t.mood].append(t.amount)
        
        analysis = {}
        for mood, amounts in mood_data.items():
            if amounts:
                analysis[mood] = {
                    'count': len(amounts),
                    'total': round(sum(amounts), 2),
                    'average': round(statistics.mean(amounts), 2),
                    'median': round(statistics.median(amounts), 2)
                }
            else:
                analysis[mood] = {
                    'count': 0,
                    'total': 0,
                    'average': 0,
                    'median': 0
                }
        
        # Find which mood leads to most spending
        if any(data['total'] > 0 for data in analysis.values()):
            highest_spending_mood = max(analysis.items(), key=lambda x: x[1]['total'])
            
            return {
                'by_mood': analysis,
                'insight': f'You spend most when feeling {highest_spending_mood[0]} (${highest_spending_mood[1]["total"]} total)',
                'highest_spending_mood': highest_spending_mood[0]
            }
        
        return {'by_mood': analysis, 'insight': 'Not enough data for mood analysis'}
    
    @staticmethod
    def predict_future_spending(transactions, target_month, target_year):
        """Predict spending for a future month based on historical patterns"""
        # Group transactions by month
        monthly_expenses = defaultdict(float)
        
        for t in transactions:
            if t.type == 'expense':
                month_key = f"{t.date.year}-{t.date.month:02d}"
                monthly_expenses[month_key] += t.amount
        
        if not monthly_expenses:
            return {'prediction': 0, 'confidence': 'low'}
        
        # Calculate average monthly spending
        avg_spending = statistics.mean(monthly_expenses.values())
        
        # Calculate trend (increasing/decreasing)
        sorted_months = sorted(monthly_expenses.items())
        if len(sorted_months) >= 3:
            recent_avg = statistics.mean([v for k, v in sorted_months[-3:]])
            older_avg = statistics.mean([v for k, v in sorted_months[:-3]]) if len(sorted_months) > 3 else avg_spending
            trend = 'increasing' if recent_avg > older_avg else 'decreasing'
        else:
            trend = 'stable'
        
        # Adjust prediction based on trend
        if trend == 'increasing':
            prediction = avg_spending * 1.1
        elif trend == 'decreasing':
            prediction = avg_spending * 0.9
        else:
            prediction = avg_spending
        
        confidence = 'high' if len(monthly_expenses) >= 6 else 'medium' if len(monthly_expenses) >= 3 else 'low'
        
        return {
            'predicted_expenses': round(prediction, 2),
            'average_historical': round(avg_spending, 2),
            'trend': trend,
            'confidence': confidence,
            'months_analyzed': len(monthly_expenses),
            'target_month': target_month,
            'target_year': target_year
        }
    
    @staticmethod
    def analyze_categories(transactions):
        """Analyze spending patterns by category"""
        category_data = defaultdict(lambda: {'income': 0, 'expense': 0, 'count': 0})
        
        for t in transactions:
            category_data[t.category][t.type] += t.amount
            category_data[t.category]['count'] += 1
        
        # Convert to list and sort by expense amount
        categories = []
        for category, data in category_data.items():
            categories.append({
                'category': category,
                'total_income': round(data['income'], 2),
                'total_expense': round(data['expense'], 2),
                'net': round(data['income'] - data['expense'], 2),
                'transaction_count': data['count']
            })
        
        categories.sort(key=lambda x: x['total_expense'], reverse=True)
        
        return {
            'categories': categories,
            'top_expense_category': categories[0]['category'] if categories else None
        }
    
    @staticmethod
    def compare_monthly_trends(transactions, months_count):
        """Compare trends across multiple months"""
        # Group by month
        monthly_data = defaultdict(lambda: {'income': 0, 'expense': 0, 'transactions': 0})
        
        for t in transactions:
            month_key = f"{t.date.year}-{t.date.month:02d}"
            monthly_data[month_key][t.type] += t.amount
            monthly_data[month_key]['transactions'] += 1
        
        # Sort and get recent months
        sorted_months = sorted(monthly_data.items())[-months_count:]
        
        comparison = []
        for month, data in sorted_months:
            comparison.append({
                'month': month,
                'income': round(data['income'], 2),
                'expenses': round(data['expense'], 2),
                'balance': round(data['income'] - data['expense'], 2),
                'transaction_count': data['transactions']
            })
        
        return {
            'monthly_comparison': comparison,
            'months_analyzed': len(comparison)
        }