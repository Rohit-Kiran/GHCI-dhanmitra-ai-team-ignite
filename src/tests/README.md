# DhanMitra AI Test Suite

Comprehensive test suite ensuring system reliability before Flask API and UI deployment.

## 📋 Test Coverage

### 1. **test_model_integrity.py** (5 tests)
Validates model artifacts and structure:
- ✅ Model files exist (classifier.pkl, label_encoder.pkl, embeddings_cache.pkl)
- ✅ Models are loadable without errors
- ✅ Label encoder has all 13 categories
- ✅ Classifier has required methods (predict, predict_proba)
- ✅ Embeddings cache structure is valid

### 2. **test_category_mapping.py** (5 tests)
Validates synthetic → real-world category remapping:
- ✅ Basic mappings (food_dining → Dining, shopping_pos → Shopping)
- ✅ Context-aware disambiguation (gas_transport → Fuel/Travel)
- ✅ Edge cases (empty, uppercase, unknown categories)
- ✅ Real-world categories list completeness
- ✅ Batch remapping functionality

### 3. **test_real_world_predictions.py** (8 test suites)
Validates predictions on 40+ real merchants:
- ✅ **Dining**: Starbucks, Zomato, Swiggy, McDonald's, KFC
- ✅ **Shopping**: Amazon, Flipkart, Myntra, BigBazaar, Reliance
- ✅ **Travel**: Uber, Ola, IndiGo, IRCTC, MakeMyTrip
- ✅ **Fuel**: IOCL, HPCL, Bharat Petroleum, Shell
- ✅ **Groceries**: DMart, BigBasket, Reliance Fresh, Grofers
- ✅ **Entertainment**: Netflix, BookMyShow, Amazon Prime, Hotstar
- ✅ **Utilities**: Airtel, Jio, BSNL, Electricity Board
- ✅ **Healthcare**: Apollo, Max, Fortis, PharmEasy

### 4. **test_edge_cases.py** (8 tests)
Validates robustness with extreme inputs:
- ✅ Empty strings, None values
- ✅ Special characters (!@#$%^&*)
- ✅ Very long inputs (1600+ characters)
- ✅ Unicode and emojis (🍕🛍️🚗)
- ✅ Mixed case and irregular spacing
- ✅ UPI patterns (GPay/123, PhonePe-456)
- ✅ Fraud prefix removal

### 5. **test_ambiguity.py** (5 tests)
Validates handling of ambiguous cases:
- ✅ Generic merchant names (Store, Payment)
- ✅ Ambiguous keywords (Shell, Metro, Apple)
- ✅ Low confidence detection and thresholds
- ✅ Overlapping categories (Amazon Pantry)
- ✅ Confidence calibration (high-confidence merchants)

### 6. **test_feedback_loop.py** (4 tests)
Validates user feedback system:
- ✅ Feedback collection mechanism
- ✅ Feedback loading from file
- ✅ Statistics generation
- ✅ File integrity and error handling

### 7. **test_explainability.py** (4 tests)
Validates explanation generation:
- ✅ Explanation generation with different methods
- ✅ Structure validation (predicted_category, confidence, top_features)
- ✅ Multiple explanation methods (logistic_regression, lime, shap)
- ✅ Edge cases (empty, unknown, numbers)

### 8. **test_performance.py** (5 tests)
Validates inference speed and resource usage:
- ✅ Single prediction speed (< 1s)
- ✅ Batch prediction speed
- ✅ Embeddings caching effectiveness
- ✅ Model loading time (< 10s)
- ✅ Concurrent predictions handling

### 9. **test_full_pipeline.py** (6 tests)
End-to-end integration tests:
- ✅ Preprocessing pipeline
- ✅ Category remapping pipeline
- ✅ Synthetic data generation pipeline
- ✅ End-to-end prediction
- ✅ Inference + explanation consistency
- ✅ Full workflow (raw input → cleaned → predicted → explained)

## 🚀 Running Tests

### Run All Tests
```bash
cd /Users/eltem@backbase.com/Desktop/GHCI
source venv/bin/activate
python src/tests/run_all_tests.py
```

### Run Individual Test Suites
```bash
# Model integrity
python src/tests/test_model_integrity.py

# Category mapping
python src/tests/test_category_mapping.py

# Real-world predictions
python src/tests/test_real_world_predictions.py

# Edge cases
python src/tests/test_edge_cases.py

# Ambiguity handling
python src/tests/test_ambiguity.py

# Feedback loop
python src/tests/test_feedback_loop.py

# Explainability
python src/tests/test_explainability.py

# Performance
python src/tests/test_performance.py

# Full pipeline
python src/tests/test_full_pipeline.py
```

## 📊 Test Statistics

- **Total Test Suites**: 9
- **Total Individual Tests**: 49
- **Coverage Areas**: Model integrity, category mapping, real-world accuracy, edge cases, ambiguity, feedback, explainability, performance, full pipeline
- **Real Merchants Tested**: 40+
- **Categories Validated**: All 13 categories

## ✅ Success Criteria

All tests must pass before proceeding with Flask API and UI development:
- ✅ Model artifacts loadable
- ✅ Category remapping 100% accurate
- ✅ Real-world predictions > 90% correct
- ✅ Edge cases handled gracefully
- ✅ Ambiguity detection working
- ✅ Feedback system functional
- ✅ Explanations generated correctly
- ✅ Performance within acceptable limits
- ✅ End-to-end pipeline functional

## 🔧 Troubleshooting

### If Tests Fail
1. **Model not found**: Run `python src/train.py --sample 20000` to retrain
2. **Import errors**: Ensure virtual environment is activated
3. **Category mismatches**: Check `src/category_mapper.py` mappings
4. **Performance issues**: Check embeddings cache size in `models/embeddings_cache.pkl`

### Common Issues
- **FileNotFoundError**: Model files missing → retrain model
- **ImportError**: Missing dependencies → run `pip install -r requirements.txt`
- **Assertion errors**: Model accuracy degraded → retrain with more data

## 📝 Next Steps

Once all tests pass:
1. ✅ **Flask API Development**: Create REST API for predictions
2. ✅ **UI Development**: Build web interface
3. ✅ **Deployment**: Deploy to production
4. ✅ **Monitoring**: Set up continuous feedback loop

## 🎯 Test Design Principles

- **No Crashes**: All tests handle errors gracefully
- **Clear Messages**: Pass/fail reasons clearly stated
- **Fast Execution**: Entire suite runs in < 2 minutes
- **Isolated**: Each test is independent
- **Comprehensive**: Covers all critical paths
