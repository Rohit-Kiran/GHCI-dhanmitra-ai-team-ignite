"""
Prediction Routes
Handles transaction categorization predictions
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from decimal import Decimal, InvalidOperation

from app.services import TransactionService, PredictionService
from app.utils import success_response, error_response, validation_error_response


predict_bp = Blueprint('predict', __name__, url_prefix='/api')


@predict_bp.route('/predict', methods=['POST'])
def predict_transaction():
    """
    Predict category for a transaction
    
    Request Body:
    {
        "user_id": "user123",
        "raw_description": "STARBUCKS COFFEE #12345",
        "amount": 5.75,
        "currency": "INR",
        "transaction_date": "2024-01-15T10:30:00"  # Optional
    }
    
    Response:
    {
        "success": true,
        "message": "Transaction categorized successfully",
        "data": {
            "transaction_id": 123,
            "predicted_category": "Food & Dining",
            "confidence": 0.95,
            "transaction": {...},
            "prediction": {...}
        }
    }
    """
    try:
        # Parse request data
        data = request.get_json()
        
        if not data:
            return validation_error_response({"error": "Request body is required"})
        
        # Validate required fields
        required_fields = ['user_id', 'raw_description', 'amount']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return validation_error_response({
                "missing_fields": missing_fields,
                "message": f"Missing required fields: {', '.join(missing_fields)}"
            })
        
        # Extract fields
        user_id = str(data.get('user_id', '')).strip()
        raw_description = data.get('raw_description', '').strip()
        amount = data.get('amount')
        currency = data.get('currency', 'INR').strip()
        transaction_date_str = data.get('transaction_date')
        
        # Validate user_id
        if not user_id:
            return validation_error_response({"user_id": "User ID cannot be empty"})
        
        # Validate raw_description
        if not raw_description:
            return validation_error_response({"raw_description": "Description cannot be empty"})
        
        # Validate amount
        try:
            amount = Decimal(str(amount))
            if amount <= 0:
                return validation_error_response({"amount": "Amount must be greater than 0"})
        except (ValueError, TypeError, InvalidOperation):
            return validation_error_response({"amount": "Invalid amount format"})
        
        # Parse transaction date
        transaction_date = None
        if transaction_date_str:
            try:
                transaction_date = datetime.fromisoformat(transaction_date_str.replace('Z', '+00:00'))
            except (ValueError, AttributeError):
                return validation_error_response({
                    "transaction_date": "Invalid date format. Use ISO 8601 format (e.g., 2024-01-15T10:30:00)"
                })
        else:
            transaction_date = datetime.utcnow()
        
        # Create transaction
        transaction = TransactionService.create_transaction(
            user_id=user_id,
            raw_description=raw_description,
            amount=amount,
            currency=currency,
            transaction_date=transaction_date
        )
        
        # Get prediction
        prediction = PredictionService.predict_category(transaction)
        
        # Build clean response without duplicates
        return success_response(
            message="Transaction categorized successfully",
            data={
                'transaction': transaction.to_dict(),
                'prediction': prediction.to_dict()
            }
        )
        
    except ValueError as e:
        return validation_error_response({"error": str(e)})
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        return error_response(
            message="Failed to categorize transaction",
            errors={"error": str(e)}
        )


@predict_bp.route('/predict/batch', methods=['POST'])
def predict_batch():
    """
    Predict categories for multiple transactions
    
    Request Body:
    {
        "user_id": "user123",
        "transactions": [
            {
                "description": "STARBUCKS COFFEE",
                "amount": 5.75,
                "currency": "USD",
                "transaction_date": "2024-01-15T10:30:00"
            },
            ...
        ]
    }
    
    Response:
    {
        "success": true,
        "message": "Batch predictions completed",
        "data": {
            "total": 10,
            "successful": 9,
            "failed": 1,
            "results": [...]
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return validation_error_response({"error": "Request body is required"})
        
        user_id = data.get('user_id', '').strip()
        transactions = data.get('transactions', [])
        
        if not user_id:
            return validation_error_response({"user_id": "User ID is required"})
        
        if not transactions or not isinstance(transactions, list):
            return validation_error_response({
                "transactions": "Transactions must be a non-empty array"
            })
        
        results = []
        successful_count = 0
        failed_count = 0
        
        for idx, txn_data in enumerate(transactions):
            try:
                # Validate transaction data
                description = txn_data.get('description', '').strip()
                amount = Decimal(str(txn_data.get('amount', 0)))
                currency = txn_data.get('currency', 'USD').strip()
                
                transaction_date_str = txn_data.get('transaction_date')
                if transaction_date_str:
                    transaction_date = datetime.fromisoformat(transaction_date_str.replace('Z', '+00:00'))
                else:
                    transaction_date = datetime.utcnow()
                
                # Create transaction
                transaction = TransactionService.create_transaction(
                    user_id=user_id,
                    raw_description=description,
                    amount=amount,
                    currency=currency,
                    transaction_date=transaction_date
                )
                
                # Get prediction
                prediction = PredictionService.predict_category(transaction)
                
                results.append({
                    'index': idx,
                    'success': True,
                    'transaction_id': transaction.id,
                    'predicted_category': prediction.predicted_category,
                    'confidence': prediction.confidence
                })
                
                successful_count += 1
                
            except Exception as e:
                results.append({
                    'index': idx,
                    'success': False,
                    'error': str(e)
                })
                failed_count += 1
        
        return success_response(
            data={
                'total': len(transactions),
                'successful': successful_count,
                'failed': failed_count,
                'results': results
            },
            message=f"Batch predictions completed: {successful_count} successful, {failed_count} failed"
        )
        
    except Exception as e:
        print(f"❌ Batch prediction error: {e}")
        return error_response(
            message="Failed to process batch predictions",
            errors={"error": str(e)}
        )
