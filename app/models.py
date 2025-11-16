"""
Database Models for DhanMitra AI Transaction Categorization System
Matches the existing database schema
"""

from datetime import datetime
from decimal import Decimal
from app.db import db


class Category(db.Model):
    """Categories table - stores all transaction categories"""
    
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Merchant(db.Model):
    """Merchants table - stores merchant information"""
    
    __tablename__ = 'merchants'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    vpa_or_name = db.Column(db.String(255), unique=True, nullable=True)
    canonical_name = db.Column(db.String(255), nullable=True)
    sample_patterns = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='merchant', lazy='dynamic')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'vpa_or_name': self.vpa_or_name,
            'canonical_name': self.canonical_name,
            'sample_patterns': self.sample_patterns,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Merchant {self.vpa_or_name}>'


class Transaction(db.Model):
    """Transactions table - stores all user transactions"""
    
    __tablename__ = 'transactions'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.String(128), nullable=True, index=True)
    raw_description = db.Column(db.Text, nullable=True)
    cleaned_description = db.Column(db.Text, nullable=True)
    amount = db.Column(db.Numeric(18, 2), nullable=True)
    currency = db.Column(db.String(8), default='INR')
    merchant_id = db.Column(db.Integer, db.ForeignKey('merchants.id', ondelete='SET NULL'), nullable=True)
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)
    source = db.Column(db.String(64), default='upload')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    # Relationships
    predictions = db.relationship('Prediction', backref='transaction', lazy='dynamic', cascade='all, delete-orphan')
    feedbacks = db.relationship('Feedback', backref='transaction', lazy='dynamic')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'merchant_id': self.merchant_id,
            'raw_description': self.raw_description,
            'cleaned_description': self.cleaned_description,
            'amount': float(self.amount) if self.amount else 0.0,
            'currency': self.currency,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Transaction {self.id}: {self.raw_description[:50]}>'


class Prediction(db.Model):
    """Predictions table - stores ML model predictions"""
    
    __tablename__ = 'predictions'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    transaction_id = db.Column(db.BigInteger, db.ForeignKey('transactions.id', ondelete='CASCADE'), nullable=False)
    predicted_category = db.Column(db.String(100), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    explanation = db.Column(db.Text, nullable=True)
    model_version = db.Column(db.String(64), nullable=True)
    predicted_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'predicted_category': self.predicted_category,
            'confidence': self.confidence,
            'explanation': self.explanation,
            'model_version': self.model_version,
            'predicted_at': self.predicted_at.isoformat() if self.predicted_at else None
        }
    
    def __repr__(self):
        return f'<Prediction {self.id}: {self.predicted_category}>'


class Feedback(db.Model):
    """Feedback table - stores user corrections"""
    
    __tablename__ = 'feedback'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    transaction_id = db.Column(db.BigInteger, db.ForeignKey('transactions.id', ondelete='SET NULL'), nullable=True)
    user_id = db.Column(db.String(128), nullable=True)
    original_category = db.Column(db.String(100), nullable=True)
    corrected_category = db.Column(db.String(100), nullable=True)
    note = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    applied = db.Column(db.Boolean, default=False, index=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'user_id': self.user_id,
            'original_category': self.original_category,
            'corrected_category': self.corrected_category,
            'note': self.note,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'applied': self.applied
        }
    
    def __repr__(self):
        return f'<Feedback {self.id}: {self.original_category} -> {self.corrected_category}>'


class TrainingLog(db.Model):
    """Training logs table - stores model training history"""
    
    __tablename__ = 'training_logs'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    model_version = db.Column(db.String(64), nullable=True)
    train_samples = db.Column(db.BigInteger, nullable=True)
    test_samples = db.Column(db.BigInteger, nullable=True)
    train_accuracy = db.Column(db.Float, nullable=True)
    test_accuracy = db.Column(db.Float, nullable=True)
    weighted_f1 = db.Column(db.Float, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'model_version': self.model_version,
            'train_samples': self.train_samples,
            'test_samples': self.test_samples,
            'train_accuracy': self.train_accuracy,
            'test_accuracy': self.test_accuracy,
            'weighted_f1': self.weighted_f1,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<TrainingLog {self.model_version}>'
