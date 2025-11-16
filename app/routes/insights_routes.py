"""
Insights Routes
Handles analytics and insights endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime

from app.services import InsightsService
from app.utils import success_response, error_response, validation_error_response


insights_bp = Blueprint('insights', __name__, url_prefix='/api')


@insights_bp.route('/insights', methods=['GET'])
def get_comprehensive_insights():
    """
    Get comprehensive insights for a user
    
    Query Parameters:
    - user_id: User identifier (required)
    - start_date: Start date (ISO format, optional)
    - end_date: End date (ISO format, optional)
    
    Response:
    {
        "success": true,
        "data": {
            "spending_summary": {...},
            "category_breakdown": {...},
            "top_merchants": {...},
            "monthly_trends": {...}
        }
    }
    """
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({
                "user_id": "User ID is required"
            })
        
        # Parse dates
        start_date = None
        end_date = None
        
        start_date_str = request.args.get('start_date')
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({
                    "start_date": "Invalid date format. Use ISO 8601 format"
                })
        
        end_date_str = request.args.get('end_date')
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({
                    "end_date": "Invalid date format. Use ISO 8601 format"
                })
        
        # Get insights
        insights = InsightsService.get_comprehensive_insights(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return success_response(data=insights)
        
    except Exception as e:
        print(f"❌ Error retrieving insights: {e}")
        return error_response(
            message="Failed to retrieve insights",
            errors={"error": str(e)}
        )


@insights_bp.route('/insights/spending', methods=['GET'])
def get_spending_summary():
    """
    Get spending summary for a user
    
    Query Parameters:
    - user_id: User identifier (required)
    - start_date: Start date (ISO format, optional)
    - end_date: End date (ISO format, optional)
    
    Response:
    {
        "success": true,
        "data": {
            "user_id": "user123",
            "total_spent": 1500.50,
            "transaction_count": 42,
            "average_transaction": 35.73
        }
    }
    """
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
        # Parse dates
        start_date = None
        end_date = None
        
        start_date_str = request.args.get('start_date')
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({
                    "start_date": "Invalid date format"
                })
        
        end_date_str = request.args.get('end_date')
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({
                    "end_date": "Invalid date format"
                })
        
        # Get spending summary
        summary = InsightsService.get_user_spending_summary(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return success_response(data=summary)
        
    except Exception as e:
        print(f"❌ Error retrieving spending summary: {e}")
        return error_response(
            message="Failed to retrieve spending summary",
            errors={"error": str(e)}
        )


@insights_bp.route('/insights/categories', methods=['GET'])
def get_category_breakdown():
    """
    Get spending breakdown by category
    
    Query Parameters:
    - user_id: User identifier (required)
    - start_date: Start date (ISO format, optional)
    - end_date: End date (ISO format, optional)
    
    Response:
    {
        "success": true,
        "data": {
            "user_id": "user123",
            "total_spent": 1500.50,
            "categories": [
                {
                    "category_name": "Food & Dining",
                    "total_spent": 450.25,
                    "transaction_count": 15,
                    "percentage": 30.0
                },
                ...
            ]
        }
    }
    """
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
        # Parse dates
        start_date = None
        end_date = None
        
        start_date_str = request.args.get('start_date')
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({"start_date": "Invalid date format"})
        
        end_date_str = request.args.get('end_date')
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({"end_date": "Invalid date format"})
        
        # Get category breakdown
        breakdown = InsightsService.get_category_breakdown(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return success_response(data=breakdown)
        
    except Exception as e:
        print(f"❌ Error retrieving category breakdown: {e}")
        return error_response(
            message="Failed to retrieve category breakdown",
            errors={"error": str(e)}
        )


@insights_bp.route('/insights/trends', methods=['GET'])
def get_monthly_trends():
    """
    Get monthly spending trends
    
    Query Parameters:
    - user_id: User identifier (required)
    - months: Number of months (default: 6)
    
    Response:
    {
        "success": true,
        "data": {
            "user_id": "user123",
            "period_months": 6,
            "trends": [
                {
                    "month": "2024-01",
                    "total_spent": 500.25,
                    "transaction_count": 20,
                    "average_transaction": 25.01
                },
                ...
            ]
        }
    }
    """
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
        months = request.args.get('months', default=6, type=int)
        
        if months < 1 or months > 24:
            return validation_error_response({
                "months": "Must be between 1 and 24"
            })
        
        # Get trends
        trends = InsightsService.get_monthly_trends(user_id=user_id, months=months)
        
        return success_response(data=trends)
        
    except Exception as e:
        print(f"❌ Error retrieving monthly trends: {e}")
        return error_response(
            message="Failed to retrieve monthly trends",
            errors={"error": str(e)}
        )


@insights_bp.route('/insights/merchants', methods=['GET'])
def get_top_merchants():
    """
    Get top merchants by spending
    
    Query Parameters:
    - user_id: User identifier (required)
    - limit: Number of merchants (default: 10)
    - start_date: Start date (ISO format, optional)
    - end_date: End date (ISO format, optional)
    
    Response:
    {
        "success": true,
        "data": {
            "user_id": "user123",
            "top_merchants": [
                {
                    "merchant_name": "Starbucks",
                    "total_spent": 150.50,
                    "visit_count": 10,
                    "average_transaction": 15.05
                },
                ...
            ]
        }
    }
    """
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
        limit = request.args.get('limit', default=10, type=int)
        
        if limit < 1 or limit > 50:
            return validation_error_response({
                "limit": "Must be between 1 and 50"
            })
        
        # Parse dates
        start_date = None
        end_date = None
        
        start_date_str = request.args.get('start_date')
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({"start_date": "Invalid date format"})
        
        end_date_str = request.args.get('end_date')
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
            except ValueError:
                return validation_error_response({"end_date": "Invalid date format"})
        
        # Get top merchants
        merchants = InsightsService.get_top_merchants(
            user_id=user_id,
            limit=limit,
            start_date=start_date,
            end_date=end_date
        )
        
        return success_response(data=merchants)
        
    except Exception as e:
        print(f"❌ Error retrieving top merchants: {e}")
        return error_response(
            message="Failed to retrieve top merchants",
            errors={"error": str(e)}
        )


@insights_bp.route('/insights/accuracy', methods=['GET'])
def get_prediction_accuracy():
    """
    Get prediction accuracy statistics
    
    Response:
    {
        "success": true,
        "data": {
            "total_predictions": 1000,
            "total_corrections": 50,
            "accuracy_rate": 95.0,
            "most_corrected_categories": [...]
        }
    }
    """
    try:
        stats = InsightsService.get_prediction_accuracy_stats()
        
        return success_response(data=stats)
        
    except Exception as e:
        print(f"❌ Error retrieving accuracy stats: {e}")
        return error_response(
            message="Failed to retrieve prediction accuracy statistics",
            errors={"error": str(e)}
        )
