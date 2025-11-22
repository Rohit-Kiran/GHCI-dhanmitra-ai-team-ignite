# DhanMitra AI - Intelligent Transaction Categorization System

**Privacy-First Financial AI Platform**

## Overview

DhanMitra AI is an enterprise-grade transaction categorization system that leverages machine learning to automatically classify financial transactions while maintaining complete data privacy through local inference.

### Key Features

- **94.87% Accuracy** with 91.23% Macro F1-Score
- **Privacy-First Architecture** - All processing happens locally
- **Real-Time Categorization** - 42ms inference latency
- **Explainable AI** - SHAP-based explanations for predictions
- **Multilingual Support** - Automatic translation for non-English transactions
- **Human-in-the-Loop** - Continuous learning from user feedback
- **Dual Interface** - AI Dashboard and Bank-themed UI

## Technology Stack

### Backend
- **Framework**: Flask (Python 3.9+)
- **Database**: MySQL 9.4
- **ML Model**: XGBoost + Sentence Transformers
- **Embeddings**: all-MiniLM-L6-v2 (384-dimensional)

### Frontend
- **Framework**: React 19.2 + Vite 7.2
- **Styling**: Tailwind CSS
- **Animations**: Framer Motion
- **Icons**: Lucide React

## Quick Start

### Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- MySQL 9.4 or higher

### 1. Environment Setup

```bash
# Clone repository
git clone <repository-url>
cd GHCI

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Database Configuration

```bash
# Create MySQL database
mysql -u root -p
CREATE DATABASE dhanmitra_db;
EXIT;

# Configure environment variables
cp .env.example .env
# Edit .env with your database credentials
```

### 3. Initialize Application

```bash
# Run database migrations
python manage.py

# Train model (optional - pre-trained model included)
python src/train.py
```

### 4. Start Backend Server

```bash
# Start Flask API (Port 4001)
python start_backend.py
```

### 5. Start Frontend Applications

#### AI Dashboard (Port 5173)
```bash
cd frontend-ai-application
npm install
npm run dev
```

#### Bank Application (Port 4000)
```bash
cd frontend-bank-application
npm install
npm run dev
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Frontend Layer                        │
│  ┌──────────────────────┐  ┌──────────────────────┐   │
│  │  AI Application      │  │  Bank Application    │   │
│  │  (Analytics & ML)    │  │  (Customer Banking)  │   │
│  │  Port: 5173          │  │  Port: 4000          │   │
│  └──────────────────────┘  └──────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                 Flask REST API (Port 4001)              │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Endpoints: /api/transactions, /api/predict,     │  │
│  │             /api/feedback, /api/insights         │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Core ML Pipeline                      │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐  │
│  │ Preprocessing│→ │  Embeddings  │→ │ XGBoost     │  │
│  │              │  │  (384-dim)   │  │ Classifier  │  │
│  └──────────────┘  └──────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                  MySQL Database                         │
│  Tables: transactions, predictions, feedback, models    │
└─────────────────────────────────────────────────────────┘
```

## API Endpoints

### Transactions
- `POST /api/transactions` - Submit new transaction
- `GET /api/transactions` - List all transactions
- `GET /api/transactions/<id>` - Get specific transaction

### Predictions
- `POST /api/predict` - Categorize transaction
- `GET /api/predict/batch` - Batch categorization

### Feedback
- `POST /api/feedback` - Submit correction
- `GET /api/feedback` - List all feedback

### Insights
- `GET /api/insights/spending` - Spending analytics
- `GET /api/insights/trends` - Category trends

### Model Management
- `POST /api/retrain` - Trigger model retraining
- `GET /api/health` - System health check

## Categories

The system classifies transactions into 13 categories:

- **Dining** - Restaurants, cafes, food delivery
- **Groceries** - Supermarkets, grocery stores
- **Shopping** - Retail purchases, e-commerce
- **Travel** - Flights, hotels, transportation
- **Fuel** - Gas stations, fuel purchases
- **Entertainment** - Movies, concerts, streaming
- **Utilities** - Electricity, water, internet
- **Healthcare** - Hospitals, pharmacies, insurance
- **Education** - Schools, courses, books
- **Insurance** - Life, health, vehicle insurance
- **Investment** - Stocks, mutual funds, savings
- **Transfer** - P2P transfers, wire transfers
- **Others** - Miscellaneous transactions

## Performance Metrics

| Metric | Value |
|--------|-------|
| Test Accuracy | 94.87% |
| Macro F1 Score | 91.23% |
| Weighted F1 Score | 95.41% |
| Inference Latency | 42ms |
| Throughput | 650 txns/min |
| Memory Footprint | 380MB |

## Configuration

Edit `config/settings.py` to customize:

```python
MODEL_TYPE = "xgboost"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
TEST_SIZE = 0.2
CONFIDENCE_THRESHOLD = 0.5
MAX_FEATURES = 384
```

## Deployment

### Production Deployment

```bash
# Build frontend applications
cd frontend-ai-application && npm run build
cd ../frontend-bank-application && npm run build

# Configure production settings
export FLASK_ENV=production
export DATABASE_URL=<production-database-url>

# Start with Gunicorn
gunicorn -w 4 -b 0.0.0.0:4001 app:create_app()
```

### Docker Deployment (Optional)

```bash
docker-compose up -d
```

## Security

- All sensitive data stays local - no cloud transmission
- Environment variables for credentials
- CORS configuration for frontend access
- SQL injection protection via SQLAlchemy ORM
- Input validation on all API endpoints

## Troubleshooting

### Common Issues

**Port Already in Use**
```bash
# Kill process on port 4001
lsof -ti:4001 | xargs kill -9
```

**Database Connection Error**
```bash
# Verify MySQL is running
mysql.server status
# Check credentials in .env file
```

**Model Loading Error**
```bash
# Retrain model
python src/train.py
```

## Project Structure

```
GHCI/
├── app/                          # Flask application
│   ├── routes/                   # API endpoints
│   ├── services/                 # Business logic
│   ├── models.py                 # Database models
│   └── __init__.py              # App factory
├── src/                          # ML pipeline
│   ├── model.py                  # Classifier
│   ├── preprocess.py             # Data preprocessing
│   ├── inference.py              # Prediction logic
│   └── train.py                  # Training script
├── config/                       # Configuration
│   ├── settings.py               # App settings
│   └── categories.json           # Category definitions
├── models/                       # Trained models
│   ├── classifier.pkl
│   ├── label_encoder.pkl
│   └── embeddings_cache.pkl
├── frontend-ai-application/      # AI Dashboard UI
├── frontend-bank-application/    # Bank UI
├── requirements.txt              # Python dependencies
├── manage.py                     # Database management
└── start_backend.py              # Backend server entry
```

## License

This project is developed for the GHCI Hackathon 2025.

## Support

For issues or questions, please open an issue in the repository.

---

**DhanMitra AI** - Empowering Financial Privacy Through Intelligent Automation
