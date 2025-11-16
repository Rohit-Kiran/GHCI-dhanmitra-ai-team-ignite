"""
Insights Service
Provides analytics and insights on transaction data
"""

from datetime import datetime, timedelta
from sqlalchemy import func, desc
from decimal import Decimal

from app.db import db
from app.models import Transaction, Category, Prediction, Feedback


class InsightsService:
    """Service for transaction analytics and insights"""
    
    @staticmethod
    def get_user_spending_summary(user_id, start_date=None, end_date=None):
        """
        Get spending summary for a user
        
        Args:
            user_id (str): User identifier
            start_date (datetime): Start date for analysis
            end_date (datetime): End date for analysis
            
        Returns:
            dict: Spending summary
        """
        query = Transaction.query.filter_by(user_id=user_id)
        
        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.filter(Transaction.transaction_date <= end_date)
        
        transactions = query.all()
        
        total_spent = sum(t.amount for t in transactions)
        transaction_count = len(transactions)
        
        avg_transaction = total_spent / transaction_count if transaction_count > 0 else 0
        
        return {
            'user_id': user_id,
            'period': {
                'start': start_date.isoformat() if start_date else None,
                'end': end_date.isoformat() if end_date else None
            },
            'total_spent': float(total_spent),
            'transaction_count': transaction_count,
            'average_transaction': float(avg_transaction)
        }
    
    @staticmethod
    def get_category_breakdown(user_id, start_date=None, end_date=None):
        """
        Get spending breakdown by category
        
        Args:
            user_id (str): User identifier
            start_date (datetime): Start date for analysis
            end_date (datetime): End date for analysis
            
        Returns:
            dict: Category breakdown
        """
        # Build query
        query = db.session.query(
            Category.name,
            Category.id,
            func.sum(Transaction.amount).label('total_amount'),
            func.count(Transaction.id).label('transaction_count')
        ).join(
            Prediction, Transaction.id == Prediction.transaction_id
        ).join(
            Category, Prediction.category_id == Category.id
        ).filter(
            Transaction.user_id == user_id
        )
        
        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.filter(Transaction.transaction_date <= end_date)
        
        results = query.group_by(Category.name, Category.id)\
            .order_by(desc('total_amount'))\
            .all()
        
        # Calculate total for percentages
        total_spent = sum(r.total_amount for r in results)
        
        categories = []
        for category_name, category_id, amount, count in results:
            percentage = (float(amount) / float(total_spent) * 100) if total_spent > 0 else 0
            
            categories.append({
                'category_id': category_id,
                'category_name': category_name,
                'total_spent': float(amount),
                'transaction_count': count,
                'percentage': round(percentage, 2)
            })
        
        return {
            'user_id': user_id,
            'total_spent': float(total_spent) if total_spent else 0.0,
            'categories': categories
        }
    
    @staticmethod
    def get_monthly_trends(user_id, months=6):
        """
        Get monthly spending trends
        
        Args:
            user_id (str): User identifier
            months (int): Number of months to analyze
            
        Returns:
            dict: Monthly trends
        """
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=months * 30)
        
        # Query transactions
        transactions = Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date <= end_date
        ).all()
        
        # Group by month
        monthly_data = {}
        
        for transaction in transactions:
            month_key = transaction.transaction_date.strftime('%Y-%m')
            
            if month_key not in monthly_data:
                monthly_data[month_key] = {
                    'total_spent': Decimal('0'),
                    'transaction_count': 0
                }
            
            monthly_data[month_key]['total_spent'] += transaction.amount
            monthly_data[month_key]['transaction_count'] += 1
        
        # Sort by month
        sorted_months = sorted(monthly_data.keys())
        
        trends = []
        for month in sorted_months:
            data = monthly_data[month]
            trends.append({
                'month': month,
                'total_spent': float(data['total_spent']),
                'transaction_count': data['transaction_count'],
                'average_transaction': float(data['total_spent'] / data['transaction_count'])
            })
        
        return {
            'user_id': user_id,
            'period_months': months,
            'trends': trends
        }
    
    @staticmethod
    def get_top_merchants(user_id, limit=10, start_date=None, end_date=None):
        """
        Get top merchants by spending
        
        Args:
            user_id (str): User identifier
            limit (int): Number of merchants to return
            start_date (datetime): Start date for analysis
            end_date (datetime): End date for analysis
            
        Returns:
            dict: Top merchants
        """
        from app.models import Merchant
        
        query = db.session.query(
            Merchant.name,
            Merchant.id,
            func.sum(Transaction.amount).label('total_spent'),
            func.count(Transaction.id).label('visit_count')
        ).join(
            Transaction, Merchant.id == Transaction.merchant_id
        ).filter(
            Transaction.user_id == user_id
        )
        
        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.filter(Transaction.transaction_date <= end_date)
        
        results = query.group_by(Merchant.name, Merchant.id)\
            .order_by(desc('total_spent'))\
            .limit(limit)\
            .all()
        
        merchants = []
        for merchant_name, merchant_id, total_spent, visit_count in results:
            avg_transaction = float(total_spent) / visit_count if visit_count > 0 else 0
            
            merchants.append({
                'merchant_id': merchant_id,
                'merchant_name': merchant_name,
                'total_spent': float(total_spent),
                'visit_count': visit_count,
                'average_transaction': round(avg_transaction, 2)
            })
        
        return {
            'user_id': user_id,
            'top_merchants': merchants
        }
    
    @staticmethod
    def get_prediction_accuracy_stats():
        """
        Get statistics on prediction accuracy based on feedback
        
        Returns:
            dict: Accuracy statistics
        """
        total_predictions = Prediction.query.count()
        total_feedback = Feedback.query.count()
        
        # Feedback indicates prediction was wrong (user corrected it)
        # So accuracy = (predictions - feedback) / predictions
        accuracy_rate = ((total_predictions - total_feedback) / total_predictions * 100) if total_predictions > 0 else 0
        
        # Get categories with most corrections
        most_corrected = db.session.query(
            Category.name,
            func.count(Feedback.id).label('correction_count')
        ).join(
            Prediction, Category.id == Prediction.category_id
        ).join(
            Feedback, Prediction.transaction_id == Feedback.transaction_id
        ).group_by(
            Category.name
        ).order_by(
            desc('correction_count')
        ).limit(5).all()
        
        return {
            'total_predictions': total_predictions,
            'total_corrections': total_feedback,
            'accuracy_rate': round(accuracy_rate, 2),
            'most_corrected_categories': [
                {'category': name, 'corrections': count}
                for name, count in most_corrected
            ]
        }
    
    @staticmethod
    def get_comprehensive_insights(user_id, start_date=None, end_date=None):
        """
        Get comprehensive insights for a user
        
        Args:
            user_id (str): User identifier
            start_date (datetime): Start date for analysis
            end_date (datetime): End date for analysis
            
        Returns:
            dict: Comprehensive insights
        """
        return {
            'spending_summary': InsightsService.get_user_spending_summary(user_id, start_date, end_date),
            'category_breakdown': InsightsService.get_category_breakdown(user_id, start_date, end_date),
            'top_merchants': InsightsService.get_top_merchants(user_id, limit=5, start_date=start_date, end_date=end_date),
            'monthly_trends': InsightsService.get_monthly_trends(user_id, months=6)
        }
