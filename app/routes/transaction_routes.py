"""
Transaction Routes
Handles transaction retrieval and management
"""

from flask import Blueprint, request, jsonify
from app.models import Transaction, Prediction
from app.db import db
from app.utils import success_response, error_response
from datetime import datetime


transaction_bp = Blueprint('transactions', __name__, url_prefix='/api')


@transaction_bp.route('/transactions', methods=['GET'])
def get_transactions():
    """
    Get all transactions with their predictions
    
    Query Parameters:
    - user_id: Filter by user ID
    - limit: Maximum number of transactions to return (default: 100)
    - offset: Number of transactions to skip (default: 0)
    
    Response:
    {
        "success": true,
        "data": {
            "transactions": [...],
            "total": 150,
            "limit": 100,
            "offset": 0
        }
    }
    """
    try:
        # Get query parameters
        user_id = request.args.get('user_id')
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        # Build query
        query = Transaction.query
        
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and order by most recent
        transactions = query.order_by(Transaction.transaction_date.desc()).limit(limit).offset(offset).all()
        
        # Format response with predictions
        transactions_data = []
        for transaction in transactions:
            # Get prediction for this transaction
            prediction = Prediction.query.filter_by(transaction_id=transaction.id).first()
            
            transaction_dict = {
                'id': transaction.id,
                'user_id': transaction.user_id,
                'raw_description': transaction.raw_description,
                'cleaned_description': transaction.cleaned_description,
                'amount': float(transaction.amount),
                'currency': transaction.currency,
                'transaction_date': transaction.transaction_date.isoformat() if transaction.transaction_date else None,
                'merchant_id': transaction.merchant_id,
                'source': transaction.source,
                'created_at': transaction.created_at.isoformat() if transaction.created_at else None,
            }
            
            # Add prediction if exists
            if prediction:
                transaction_dict['prediction'] = {
                    'id': prediction.id,
                    'predicted_category': prediction.predicted_category,
                    'confidence': float(prediction.confidence) if prediction.confidence else None,
                    'explanation': prediction.explanation,
                    'model_version': prediction.model_version,
                    'predicted_at': prediction.predicted_at.isoformat() if prediction.predicted_at else None,
                }
            
            transactions_data.append(transaction_dict)
        
        return success_response(
            data={
                'transactions': transactions_data,
                'total': total,
                'limit': limit,
                'offset': offset
            },
            message=f"Retrieved {len(transactions_data)} transactions"
        )
        
    except ValueError as e:
        return error_response(f"Invalid parameter: {str(e)}", 400)
    except Exception as e:
        print(f"❌ Error fetching transactions: {str(e)}")
        return error_response("Failed to fetch transactions", 500)


@transaction_bp.route('/transactions/<int:transaction_id>', methods=['GET'])
def get_transaction(transaction_id):
    """
    Get a specific transaction by ID with its prediction
    
    Response:
    {
        "success": true,
        "data": {
            "transaction": {...},
            "prediction": {...}
        }
    }
    """
    try:
        transaction = Transaction.query.get(transaction_id)
        
        if not transaction:
            return error_response(f"Transaction {transaction_id} not found", 404)
        
        prediction = Prediction.query.filter_by(transaction_id=transaction.id).first()
        
        transaction_dict = {
            'id': transaction.id,
            'user_id': transaction.user_id,
            'raw_description': transaction.raw_description,
            'cleaned_description': transaction.cleaned_description,
            'amount': float(transaction.amount),
            'currency': transaction.currency,
            'transaction_date': transaction.transaction_date.isoformat() if transaction.transaction_date else None,
            'merchant_id': transaction.merchant_id,
            'source': transaction.source,
            'created_at': transaction.created_at.isoformat() if transaction.created_at else None,
        }
        
        prediction_dict = None
        if prediction:
            prediction_dict = {
                'id': prediction.id,
                'predicted_category': prediction.predicted_category,
                'confidence': float(prediction.confidence) if prediction.confidence else None,
                'explanation': prediction.explanation,
                'model_version': prediction.model_version,
                'predicted_at': prediction.predicted_at.isoformat() if prediction.predicted_at else None,
            }
        
        return success_response(
            data={
                'transaction': transaction_dict,
                'prediction': prediction_dict
            },
            message="Transaction retrieved successfully"
        )
        
    except Exception as e:
        print(f"❌ Error fetching transaction: {str(e)}")
        return error_response("Failed to fetch transaction", 500)
