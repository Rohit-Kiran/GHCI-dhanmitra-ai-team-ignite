"""
DhanMitra AI - Configuration Settings
Central configuration for the entire project.
"""

import os
from pathlib import Path

# Project Root
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODEL_DIR = PROJECT_ROOT / "models"
CONFIG_DIR = PROJECT_ROOT / "config"
SRC_DIR = PROJECT_ROOT / "src"

# Data Paths
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
DATASET_PATH = RAW_DATA_DIR / "credit_card_transactions.csv"
FEEDBACK_PATH = PROCESSED_DATA_DIR / "feedback.csv"

# Model Paths
CLASSIFIER_PATH = MODEL_DIR / "classifier.pkl"
LABEL_ENCODER_PATH = MODEL_DIR / "label_encoder.pkl"
EMBEDDINGS_CACHE_PATH = MODEL_DIR / "embeddings_cache.pkl"

# Config Paths
CATEGORIES_CONFIG_PATH = CONFIG_DIR / "categories.json"

# Model Configuration
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CLASSIFIER_TYPE = "logistic_regression"  # Options: logistic_regression, xgboost, neural_network

# Training Configuration
TEST_SIZE = 0.2
RANDOM_STATE = 42
AUGMENTATION_FACTOR = 3  # Number of augmented samples per original sample
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for predictions

# Model Hyperparameters
LOGISTIC_REGRESSION_PARAMS = {
    'max_iter': 1000,
    'multi_class': 'multinomial',
    'solver': 'lbfgs',
    'class_weight': 'balanced',
    'random_state': RANDOM_STATE,
}

XGBOOST_PARAMS = {
    'n_estimators': 200,
    'max_depth': 6,
    'learning_rate': 0.1,
    'objective': 'multi:softprob',
    'random_state': RANDOM_STATE,
    'n_jobs': -1,
}

NEURAL_NETWORK_PARAMS = {
    'hidden_layer_sizes': (256, 128),
    'activation': 'relu',
    'solver': 'adam',
    'max_iter': 500,
    'random_state': RANDOM_STATE,
    'early_stopping': True,
    'validation_fraction': 0.1,
}

# Preprocessing Configuration
MIN_TEXT_LENGTH = 3  # Minimum number of characters for valid text
MIN_WORD_COUNT = 2   # Minimum number of words for valid transaction

# Explainability Configuration
LIME_NUM_FEATURES = 10  # Number of features to show in LIME explanations
SHAP_NUM_SAMPLES = 100  # Number of samples for SHAP explanations

# Database Configuration (for future use)
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'dhanmitra'),
}

# API Configuration (for future Flask API)
API_HOST = os.getenv('API_HOST', '0.0.0.0')
API_PORT = int(os.getenv('API_PORT', 5000))
API_DEBUG = os.getenv('API_DEBUG', 'True').lower() == 'true'

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Create directories if they don't exist
for directory in [DATA_DIR, MODEL_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


def load_categories_config():
    """Load categories configuration from JSON file."""
    import json
    
    if not CATEGORIES_CONFIG_PATH.exists():
        raise FileNotFoundError(f"Categories config not found: {CATEGORIES_CONFIG_PATH}")
    
    with open(CATEGORIES_CONFIG_PATH, 'r') as f:
        return json.load(f)


def save_categories_config(config: dict):
    """Save categories configuration to JSON file."""
    import json
    
    with open(CATEGORIES_CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)


if __name__ == "__main__":
    print("DhanMitra AI Configuration")
    print("=" * 80)
    print(f"Project Root:     {PROJECT_ROOT}")
    print(f"Dataset Path:     {DATASET_PATH}")
    print(f"Model Directory:  {MODEL_DIR}")
    print(f"Embedding Model:  {EMBEDDING_MODEL_NAME}")
    print(f"Test Size:        {TEST_SIZE}")
    print(f"Random State:     {RANDOM_STATE}")
    print("=" * 80)
