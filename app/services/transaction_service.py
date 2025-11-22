"""
Transaction Service
Handles transaction creation, sanitization, and merchant linking
"""

from datetime import datetime
from decimal import Decimal
from app.db import db
from app.models import Transaction, Merchant
from app.utils.text_cleaner import clean_transaction_text, normalize_merchant_name, extract_merchant_from_description


class TransactionService:
    """Service for managing transactions"""
    
    @staticmethod
    def create_transaction(user_id, raw_description, amount, transaction_date, currency='INR'):
        """
        Create a new transaction with cleaned text and merchant linking
        
        Args:
            user_id (int): User ID
            raw_description (str): Raw transaction description
            amount (float/Decimal): Transaction amount
            transaction_date (datetime/str): Transaction date
            currency (str): Currency code (default: INR)
            
        Returns:
            Transaction: Created transaction object
            
        Raises:
            ValueError: If validation fails
        """
        # Validate inputs
        if not user_id:
            raise ValueError("Valid user_id is required")
        
        # Convert user_id to string if it's an integer (models expect string)
        user_id = str(user_id)
        
        if not raw_description or not isinstance(raw_description, str):
            raise ValueError("Valid raw_description is required")
        
        if amount is None or float(amount) < 0:
            raise ValueError("Valid non-negative amount is required")
        
        # Parse transaction date if string
        if isinstance(transaction_date, str):
            try:
                transaction_date = datetime.fromisoformat(transaction_date.replace('Z', '+00:00'))
            except Exception:
                raise ValueError("Invalid transaction_date format. Use ISO 8601 format")
        
        if not isinstance(transaction_date, datetime):
            raise ValueError("transaction_date must be datetime or ISO string")
        
        # Translate to English if needed (before cleaning)
        from app.services.translation_service import TranslationService
        translation_result = TranslationService.translate_transaction_description(raw_description)
        
        # Use translated text if available
        text_for_cleaning = translation_result['translated'] if translation_result['was_translated'] else raw_description
        
        # Clean the description
        cleaned_description = clean_transaction_text(text_for_cleaning)
        
        # Extract and link merchant
        merchant = TransactionService._get_or_create_merchant(raw_description, cleaned_description)
        
        # Create transaction
        transaction = Transaction(
            user_id=user_id,
            merchant_id=merchant.id if merchant else None,
            raw_description=raw_description,
            cleaned_description=cleaned_description,
            amount=Decimal(str(amount)),
            currency=currency,
            transaction_date=transaction_date
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return transaction
    
    @staticmethod
    def _get_or_create_merchant(raw_description, cleaned_description):
        """
        Get existing merchant or create new one
        
        Args:
            raw_description (str): Original description
            cleaned_description (str): Cleaned description
            
        Returns:
            Merchant: Merchant object or None
        """
        try:
            # Extract merchant name from cleaned description
            merchant_name = extract_merchant_from_description(cleaned_description)
            
            if not merchant_name or len(merchant_name) < 2:
                return None
            
            # Normalize for matching
            normalized_name = normalize_merchant_name(merchant_name)
            
            # Try to find existing merchant
            merchant = Merchant.query.filter_by(normalized_name=normalized_name).first()
            
            if not merchant:
                # Create new merchant
                merchant = Merchant(
                    name=merchant_name,
                    normalized_name=normalized_name
                )
                db.session.add(merchant)
                db.session.flush()  # Get ID without committing
            
            return merchant
            
        except Exception as e:
            print(f"⚠️  Error getting/creating merchant: {e}")
            return None
    
    @staticmethod
    def get_transaction_by_id(transaction_id):
        """
        Get transaction by ID
        
        Args:
            transaction_id (int): Transaction ID
            
        Returns:
            Transaction: Transaction object or None
        """
        return Transaction.query.get(transaction_id)
    
    @staticmethod
    def get_user_transactions(user_id, limit=100, offset=0):
        """
        Get transactions for a specific user
        
        Args:
            user_id (int): User ID
            limit (int): Maximum number of transactions to return
            offset (int): Number of transactions to skip
            
        Returns:
            list: List of Transaction objects
        """
        return Transaction.query.filter_by(user_id=user_id)\
            .order_by(Transaction.transaction_date.desc())\
            .limit(limit)\
            .offset(offset)\
            .all()
    
    @staticmethod
    def get_transactions_in_date_range(user_id, start_date, end_date):
        """
        Get transactions within a date range
        
        Args:
            user_id (int): User ID
            start_date (datetime): Start date
            end_date (datetime): End date
            
        Returns:
            list: List of Transaction objects
        """
        return Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date <= end_date
        ).order_by(Transaction.transaction_date.desc()).all()
