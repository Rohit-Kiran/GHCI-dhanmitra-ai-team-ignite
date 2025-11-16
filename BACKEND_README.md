# DhanMitra AI - Backend API

Complete Flask-based REST API for the DhanMitra AI Transaction Categorization System with MySQL database integration.

## 🏗️ Architecture

```
app/
├── __init__.py          # Flask app factory
├── config.py            # Configuration management
├── db.py                # Database initialization
├── models.py            # SQLAlchemy database models
├── routes/              # API route handlers
│   ├── predict_routes.py
│   ├── feedback_routes.py
│   ├── retrain_routes.py
│   ├── insights_routes.py
│   └── health_routes.py
├── services/            # Business logic layer
│   ├── transaction_service.py
│   ├── prediction_service.py
│   ├── feedback_service.py
│   ├── retrain_service.py
│   └── insights_service.py
└── utils/               # Utility functions
    ├── text_cleaner.py
    └── response_format.py
```

## 📦 Database Schema

### Tables

1. **categories** - Transaction categories (Food, Transport, etc.)
2. **merchants** - Merchant information with normalized names
3. **transactions** - User transactions with descriptions and amounts
4. **predictions** - ML model predictions with confidence scores
5. **feedback** - User corrections for improving the model
6. **training_logs** - Model training history and metrics

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8+
- MySQL 8.0+
- Virtual environment (recommended)

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `.env.example` to `.env` and update with your settings:

```bash
cp .env.example .env
```

Edit `.env`:
```env
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASS=your_password_here
DB_NAME=dhanmitra

# Flask Configuration
FLASK_SECRET_KEY=your-secret-key-here
FLASK_ENV=development

# API Security
ADMIN_API_KEY=your-admin-api-key-here

# Model Configuration
MODEL_DIR=models/
MODEL_VERSION=v1.0.0
```

### 4. Setup MySQL Database

Create the database:
```bash
mysql -u root -p
CREATE DATABASE dhanmitra;
exit
```

### 5. Initialize Database

```bash
python manage.py setup
```

This will:
- Create all database tables
- Seed default categories (13 categories)

### 6. Run the Server

```bash
python -m app
```

Or use Flask CLI:
```bash
flask run
```

Server will start at: `http://localhost:5000`

## 📡 API Endpoints

### Health Check

**GET** `/api/health`
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "model": {"version": "v1.0.0", "status": "loaded"},
    "database": {"status": "connected"}
  }
}
```

### 1. Predict Category

**POST** `/api/predict`

Categorize a single transaction using ML.

**Request:**
```json
{
  "user_id": "user123",
  "description": "STARBUCKS COFFEE #12345",
  "amount": 5.75,
  "currency": "USD",
  "transaction_date": "2024-01-15T10:30:00"
}
```

**Response:**
```json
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
```

### 2. Batch Predict

**POST** `/api/predict/batch`

Categorize multiple transactions at once.

**Request:**
```json
{
  "user_id": "user123",
  "transactions": [
    {
      "description": "STARBUCKS COFFEE",
      "amount": 5.75,
      "currency": "USD"
    },
    ...
  ]
}
```

### 3. Submit Feedback

**POST** `/api/feedback`

Correct a prediction for model improvement.

**Request:**
```json
{
  "transaction_id": 123,
  "corrected_category_id": 5,
  "user_id": "user123",
  "note": "Should be Food & Dining"
}
```

### 4. Get Insights

**GET** `/api/insights?user_id=user123`

Get comprehensive spending analytics.

**Optional Parameters:**
- `start_date`: ISO format date
- `end_date`: ISO format date

**Response:**
```json
{
  "success": true,
  "data": {
    "spending_summary": {
      "total_spent": 1500.50,
      "transaction_count": 42,
      "average_transaction": 35.73
    },
    "category_breakdown": {...},
    "top_merchants": {...},
    "monthly_trends": {...}
  }
}
```

### 5. Retrain Model

**POST** `/api/retrain`

Trigger model retraining with feedback data (Admin only).

**Headers:**
```
X-API-Key: your-admin-api-key
```

**Request:**
```json
{
  "min_feedback_count": 10,
  "include_feedback": true
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "model_version": "v1.2.3",
    "training_samples": 150,
    "feedback_applied": 50,
    "accuracy": 0.92,
    "f1_score": 0.89,
    "duration_seconds": 45.2
  }
}
```

## 🔧 Management Commands

### Initialize Database
```bash
python manage.py init
```

### Seed Categories
```bash
python manage.py seed
```

### Show Statistics
```bash
python manage.py stats
```

### Reset Database (⚠️ Deletes all data)
```bash
python manage.py reset
```

### Complete Setup
```bash
python manage.py setup
```

## 🧪 Testing the API

### Using curl

**Health Check:**
```bash
curl http://localhost:5000/api/health
```

**Predict Transaction:**
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "description": "STARBUCKS COFFEE",
    "amount": 5.75,
    "currency": "USD"
  }'
```

**Get Insights:**
```bash
curl "http://localhost:5000/api/insights?user_id=user123"
```

### Using Python

```python
import requests

# Predict category
response = requests.post('http://localhost:5000/api/predict', json={
    'user_id': 'user123',
    'description': 'STARBUCKS COFFEE',
    'amount': 5.75,
    'currency': 'USD'
})

print(response.json())
```

## 📊 Database Models

### Category
- `id`: Primary key
- `name`: Category name (e.g., "Food & Dining")
- `description`: Category description
- `created_at`: Timestamp

### Merchant
- `id`: Primary key
- `name`: Original merchant name
- `normalized_name`: Cleaned/normalized name
- `created_at`: Timestamp

### Transaction
- `id`: Primary key
- `user_id`: User identifier
- `merchant_id`: Foreign key to merchants
- `raw_description`: Original description
- `cleaned_description`: Processed description
- `amount`: Transaction amount (Decimal)
- `currency`: Currency code (USD, EUR, etc.)
- `transaction_date`: Transaction timestamp
- `created_at`: Record creation timestamp

### Prediction
- `id`: Primary key
- `transaction_id`: Foreign key to transactions
- `category_id`: Foreign key to categories
- `confidence`: Prediction confidence (0-1)
- `model_version`: Model version used
- `explanation`: Prediction explanation
- `created_at`: Timestamp

### Feedback
- `id`: Primary key
- `transaction_id`: Foreign key to transactions
- `corrected_category_id`: Foreign key to categories
- `user_id`: User who submitted feedback
- `note`: Optional feedback note
- `applied`: Whether feedback was used in training
- `applied_at`: When feedback was applied
- `created_at`: Timestamp

### TrainingLog
- `id`: Primary key
- `model_version`: Version identifier
- `training_samples`: Number of samples used
- `accuracy`: Model accuracy
- `f1_score`: F1 score
- `feedback_count`: Feedback samples used
- `training_duration_seconds`: Training time
- `notes`: Additional notes
- `created_at`: Timestamp

## 🔐 Security

### API Key Authentication

The `/api/retrain` endpoint requires admin authentication:

**Header:**
```
X-API-Key: your-admin-api-key
```

Set in `.env`:
```env
ADMIN_API_KEY=your-secure-admin-key-here
```

### Database Security

- Use strong MySQL passwords
- Never commit `.env` to version control
- Keep `FLASK_SECRET_KEY` secret and random

## 🐛 Troubleshooting

### Database Connection Errors

1. Check MySQL is running:
```bash
mysql -u root -p
```

2. Verify database exists:
```sql
SHOW DATABASES;
```

3. Check credentials in `.env`

### Import Errors

Make sure virtual environment is activated:
```bash
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### Model Not Loading

1. Ensure trained model exists:
```bash
ls models/
```

2. Train the model if missing:
```bash
python src/train.py
```

## 📝 Response Format

All API responses follow this format:

**Success:**
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {...}
}
```

**Error:**
```json
{
  "success": false,
  "message": "Error description",
  "errors": {...}
}
```

## 🚦 HTTP Status Codes

- `200 OK` - Successful request
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Missing or invalid API key
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

## 📚 Additional Resources

- **ML Model Documentation**: See `docs/model_architecture.md`
- **Frontend Integration**: See `docs/api_integration.md`
- **Deployment Guide**: See `docs/deployment.md`

## 🤝 Contributing

1. Follow PEP 8 style guidelines
2. Add tests for new features
3. Update documentation
4. Create pull requests

## 📄 License

MIT License - See LICENSE file for details

---

**DhanMitra AI** - Intelligent Transaction Categorization System
