"""
DhanMitra AI - Transaction Categorization Engine
Self-Learning & Explainable AI for Transaction Classification
"""

__version__ = "1.0.0"
__author__ = "DhanMitra AI Team"

from .preprocess import clean_description
from .model import TransactionClassifier
from .inference import InferenceEngine
from .feedback import FeedbackManager

__all__ = [
    'clean_description',
    'TransactionClassifier',
    'InferenceEngine',
    'FeedbackManager',
]
