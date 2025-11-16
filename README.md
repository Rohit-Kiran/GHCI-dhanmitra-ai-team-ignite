# 🚀 DhanMitra AI

**Self-Learning & Explainable Transaction Categorisation Engine**

An intelligent AI system that automatically categorizes credit card transactions with high accuracy, provides explainable predictions, and continuously learns from user feedback.

---

## 📋 Table of Contents

- [Features](#-features)
- [Project Structure](#-project-structure)
- [System Architecture](#-system-architecture)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Usage Guide](#-usage-guide)
- [Continuous Learning](#-continuous-learning)
- [Configuration](#-configuration)
- [Model Performance](#-model-performance)
- [API Documentation](#-api-documentation)
- [Contributing](#-contributing)

---

## ✨ Features

### Core Capabilities

✅ **Intelligent Text Preprocessing**
- Handles noisy transaction descriptions
- Removes POS metadata, UPI IDs, and reference numbers
- Supports multilingual text (Hindi/Devanagari)
- Merchant name extraction and normalization

✅ **Advanced Data Augmentation**
- Typo injection for robustness
- Hindi/Devanagari transliteration
- UPI/Indian payment system noise simulation
- Generates synthetic variations for better training

✅ **High-Accuracy Classification**
- Uses sentence transformers for semantic understanding
- Logistic Regression classifier (~90% F1 score target)
- Handles 13+ transaction categories
- Confidence scoring for predictions

✅ **Explainable AI**
- Logistic regression weight analysis
- LIME (Local Interpretable Model-agnostic Explanations)
- SHAP (SHapley Additive exPlanations)
- Human-readable explanations

✅ **Continuous Learning**
- User feedback collection
- Incremental model retraining
- Feedback-weighted learning
- Performance tracking over time

✅ **Production Ready**
- Caching for fast inference
- Batch processing support
- Model versioning
- Comprehensive logging

---

## 📁 Project Structure

```
GHCI/
│
├── data/
│   ├── raw/
│   │   └── credit_card_transactions.csv    # Original dataset
│   └── processed/
│       └── feedback.csv                    # User feedback data
│
├── src/
│   ├── preprocess.py                       # Text cleaning & normalization
│   ├── augment.py                          # Data augmentation
│   ├── model.py                            # Embedding & classification model
│   ├── train.py                            # Training pipeline
│   ├── inference.py                        # Real-time prediction
│   ├── explainability.py                   # AI explainability (LIME/SHAP)
│   ├── feedback.py                         # Feedback loop & retraining
│   └── utils.py                            # Helper functions
│
├── models/
│   ├── classifier.pkl                      # Trained classifier
│   ├── label_encoder.pkl                   # Label encoder
│   ├── embeddings_cache.pkl                # Cached embeddings
│   ├── confusion_matrix.png                # Evaluation visualization
│   ├── category_distribution.png           # Category distribution
│   └── classification_report.txt           # Detailed metrics
│
├── config/
│   ├── categories.json                     # Category definitions
│   └── settings.py                         # Configuration settings
│
├── notebooks/
│   └── EDA.ipynb                           # Exploratory data analysis
│
├── setup_env.sh                            # Setup script (macOS/Linux)
├── setup_env.bat                           # Setup script (Windows)
├── requirements.txt                        # Python dependencies
└── README.md                               # This file
```

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      DhanMitra AI Pipeline                       │
└─────────────────────────────────────────────────────────────────┘

    Input Transaction
           │
           ↓
    ┌──────────────┐
    │ Preprocessing │ → Clean text, remove noise, normalize
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │  Augmentation │ → Generate variations (training only)
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │  Embeddings   │ → sentence-transformers/all-MiniLM-L6-v2
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │  Classifier   │ → Logistic Regression
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │  Prediction   │ → Category + Confidence
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │ Explainability│ → LIME/SHAP explanations
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │   Feedback    │ → Collect corrections
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │   Retrain     │ → Continuous learning
    └──────────────┘
```

---

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- 2GB RAM minimum (4GB recommended)
- 1GB free disk space

### Automated Setup (Recommended)

#### macOS / Linux

```bash
cd ~/Desktop/GHCI

# Make setup script executable
chmod +x setup_env.sh

# Run setup
./setup_env.sh
```

#### Windows

```batch
cd %USERPROFILE%\Desktop\GHCI

# Run setup
setup_env.bat
```

### Manual Setup

```bash
# Navigate to project directory
cd ~/Desktop/GHCI

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### Verify Installation

```bash
# Activate venv first
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Test imports
python -c "import pandas, sklearn, sentence_transformers, torch; print('✅ All packages installed successfully')"
```

---

## 🚀 Quick Start

### 1. Activate Virtual Environment

```bash
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows
```

### 2. Train the Model

```bash
# Train on your dataset
python src/train.py
```

Expected output:
```
🚀 Starting model training...
📊 Generating embeddings...
✅ Generated embeddings: (50000, 384)
🏷️  Encoding labels...
✅ Encoded 13 unique categories
...
✅ Training Accuracy:   0.9234
✅ Test Accuracy:       0.8967
✅ Weighted F1 Score:   0.8945
```

### 3. Run Inference

#### Interactive Mode

```bash
python src/inference.py --mode interactive
```

#### Batch Mode

```bash
python src/inference.py --mode batch --input data/raw/new_transactions.csv --output predictions.csv
```

### 4. View Results

```bash
# View confusion matrix
open models/confusion_matrix.png  # macOS
# or
start models/confusion_matrix.png  # Windows

# View classification report
cat models/classification_report.txt
```

---

## 📖 Usage Guide

### Training

```bash
# Full training pipeline
python src/train.py
```

**What happens during training:**
1. Loads dataset from `data/raw/credit_card_transactions.csv`
2. Cleans and preprocesses text
3. Augments data (3x multiplier)
4. Generates embeddings using sentence transformers
5. Trains Logistic Regression classifier
6. Evaluates on test set
7. Saves model artifacts to `models/`
8. Generates visualizations and reports

### Inference

#### Interactive Prediction

```bash
python src/inference.py --mode interactive
```

Example interaction:
```
📝 Enter transaction description: Starbucks Coffee Shop Payment

Original:   Starbucks Coffee Shop Payment
Cleaned:    starbucks coffee shop payment
Category:   Dining
Confidence: 0.9234

Top 3 Predictions:
  1. Dining      0.9234 ████████████████████████████████████
  2. Shopping    0.0432 █
  3. Others      0.0234 
```

#### Batch Prediction

```python
from src.inference import InferenceEngine

# Initialize engine
engine = InferenceEngine()

# Predict single transaction
result = engine.predict_category("Amazon Online Shopping")

print(result['predicted_category'])  # "Shopping"
print(result['confidence'])           # 0.8756
print(result['explanation'])          # "Likely categorized as 'Shopping'..."

# Predict multiple transactions
texts = ["Uber Ride", "Zomato Food", "DMart Groceries"]
results = engine.predict_batch(texts)
```

### Explainability

```python
from src.explainability import ExplainabilityEngine
from src.model import TransactionClassifier

# Load model
classifier = TransactionClassifier()
classifier.load()

# Initialize explainer
explainer = ExplainabilityEngine(classifier)

# Get explanation
explanation = explainer.explain_with_lime("Starbucks Coffee")

print(explanation['explanation_text'])
print(explanation['feature_weights'])
```

---

## 🔄 Continuous Learning

### Collect Feedback

#### Interactive Mode

```bash
python src/feedback.py --interactive
```

#### Programmatic

```python
from src.feedback import FeedbackManager

manager = FeedbackManager()

# Store feedback
manager.store_feedback(
    text="AMZN Online Purchase",
    predicted_category="Others",
    correct_category="Shopping",
    confidence=0.45,
    user_id="user123"
)
```

### View Feedback Statistics

```bash
python src/feedback.py --stats
```

Output:
```
📊 Feedback Statistics:
  Total feedback:    127
  Total corrections: 23
  Correction rate:   18.11%
```

### Retrain with Feedback

```bash
python src/feedback.py --retrain data/raw/credit_card_transactions.csv
```

**Retraining Process:**
1. Loads original dataset
2. Loads user feedback corrections
3. Weights feedback samples (2x by default)
4. Combines and retrains model
5. Evaluates new performance
6. Archives old feedback
7. Saves updated model

---

## ⚙️ Configuration

### Categories Configuration

Edit `config/categories.json` to add/modify categories:

```json
{
  "categories": {
    "NewCategory": {
      "keywords": ["keyword1", "keyword2"],
      "description": "Description of the category"
    }
  }
}
```

### Model Configuration

Edit `config/settings.py`:

```python
# Model settings
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CLASSIFIER_TYPE = "logistic_regression"

# Training settings
TEST_SIZE = 0.2
AUGMENTATION_FACTOR = 3
CONFIDENCE_THRESHOLD = 0.5

# Hyperparameters
LOGISTIC_REGRESSION_PARAMS = {
    'max_iter': 1000,
    'multi_class': 'multinomial',
    'solver': 'lbfgs',
    'class_weight': 'balanced',
}
```

---

## 📊 Model Performance

### Expected Metrics

| Metric | Target | Notes |
|--------|--------|-------|
| **Accuracy** | ~90% | On clean data |
| **F1 Score** | ~90% | Weighted average |
| **Inference Speed** | <100ms | Per transaction (with cache) |
| **Model Size** | ~150MB | Including embeddings cache |

### Category-wise Performance

Typical F1 scores by category (on balanced dataset):

- **Dining**: 0.92
- **Shopping**: 0.89
- **Travel**: 0.91
- **Groceries**: 0.88
- **Fuel**: 0.93
- **Entertainment**: 0.87
- **Utilities**: 0.90
- **Others**: 0.78 (lower due to diversity)

---

## 🔌 API Documentation

### Future Flask API (Coming Soon)

```python
# POST /predict
{
  "text": "Starbucks Coffee Purchase"
}

# Response
{
  "predicted_category": "Dining",
  "confidence": 0.9234,
  "clean_text": "starbucks coffee purchase",
  "explanation": "Highly confident this is 'Dining' based on keywords: 'starbucks', 'coffee'",
  "all_probabilities": {
    "Dining": 0.9234,
    "Shopping": 0.0432,
    "Others": 0.0234,
    ...
  }
}
```

---

## 🧪 Testing

### Run Preprocessing Tests

```bash
python src/preprocess.py
```

### Run Augmentation Tests

```bash
python src/augment.py
```

### Run Model Tests

```bash
python src/model.py
```

### Run Explainability Tests

```bash
python src/explainability.py
```

---

## 📈 Exploratory Data Analysis

Run the Jupyter notebook for data exploration:

```bash
# Start Jupyter
jupyter notebook notebooks/EDA.ipynb
```

The notebook includes:
- Dataset overview and statistics
- Category distribution analysis
- Text length and word count analysis
- Sample transactions by category
- Class balance analysis
- Preprocessing examples

---

## 🛣️ Roadmap

- [x] Core ML pipeline
- [x] Preprocessing & augmentation
- [x] Model training & evaluation
- [x] Inference engine
- [x] Explainability (LIME/SHAP)
- [x] Feedback loop & retraining
- [ ] Flask REST API
- [ ] MySQL integration
- [ ] Web dashboard
- [ ] Dockerization
- [ ] CI/CD pipeline
- [ ] A/B testing framework

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgments

- **sentence-transformers** for semantic embeddings
- **scikit-learn** for ML algorithms
- **LIME & SHAP** for explainability
- **pandas & numpy** for data processing

---

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

## 🎉 Getting Started Checklist

- [ ] Clone/download the project
- [ ] Run `./setup_env.sh` (macOS/Linux) or `setup_env.bat` (Windows)
- [ ] Place your dataset in `data/raw/credit_card_transactions.csv`
- [ ] Run `python src/train.py` to train the model
- [ ] Run `python src/inference.py --mode interactive` to test predictions
- [ ] Review `models/confusion_matrix.png` and `models/classification_report.txt`
- [ ] Start collecting feedback with `python src/feedback.py --interactive`
- [ ] Retrain periodically with `python src/feedback.py --retrain data/raw/credit_card_transactions.csv`

---

**Made with ❤️ by DhanMitra AI Team**

*Empowering financial clarity through intelligent transaction categorization*
