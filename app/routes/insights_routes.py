
from flask import Blueprint, request, jsonify
from datetime import datetime

from app.services import InsightsService
from app.utils import success_response, error_response, validation_error_response

insights_bp = Blueprint('insights', __name__, url_prefix='/api')

@insights_bp.route('/insights', methods=['GET'])
def get_comprehensive_insights():
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({
                "user_id": "User ID is required"
            })
        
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
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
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
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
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
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
        months = request.args.get('months', default=6, type=int)
        
        if months < 1 or months > 24:
            return validation_error_response({
                "months": "Must be between 1 and 24"
            })
        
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
    try:
        user_id = request.args.get('user_id', '').strip()
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
        limit = request.args.get('limit', default=10, type=int)
        
        if limit < 1 or limit > 50:
            return validation_error_response({
                "limit": "Must be between 1 and 50"
            })
        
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
    try:
        stats = InsightsService.get_prediction_accuracy_stats()
        
        return success_response(data=stats)
        
    except Exception as e:
        print(f"❌ Error retrieving accuracy stats: {e}")
        return error_response(
            message="Failed to retrieve prediction accuracy statistics",
            errors={"error": str(e)}
        )
