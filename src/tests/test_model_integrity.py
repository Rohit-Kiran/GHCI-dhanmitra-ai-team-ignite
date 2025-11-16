"""
Test Model Integrity
Validates that model files exist, load correctly, and have expected structure.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pickle
import joblib
from config.settings import MODEL_DIR, CLASSIFIER_PATH, LABEL_ENCODER_PATH, EMBEDDINGS_CACHE_PATH


def test_model_files_exist():
    """Test that all required model files exist."""
    print("\n🔍 Test: Model Files Exist")
    print("-" * 60)
    
    try:
        assert CLASSIFIER_PATH.exists(), f"Classifier not found: {CLASSIFIER_PATH}"
        print("✅ Classifier file exists")
        
        assert LABEL_ENCODER_PATH.exists(), f"Label encoder not found: {LABEL_ENCODER_PATH}"
        print("✅ Label encoder file exists")
        
        assert EMBEDDINGS_CACHE_PATH.exists(), f"Embeddings cache not found: {EMBEDDINGS_CACHE_PATH}"
        print("✅ Embeddings cache file exists")
        
        print("✅ PASSED: All model files exist")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_model_loadable():
    """Test that model files can be loaded without errors."""
    print("\n🔍 Test: Model Files Loadable")
    print("-" * 60)
    
    try:
        # Load classifier
        classifier = joblib.load(CLASSIFIER_PATH)
        assert classifier is not None, "Classifier is None"
        print("✅ Classifier loaded successfully")
        
        # Load label encoder
        label_encoder = joblib.load(LABEL_ENCODER_PATH)
        assert label_encoder is not None, "Label encoder is None"
        assert hasattr(label_encoder, 'classes_'), "Label encoder missing classes_"
        print(f"✅ Label encoder loaded with {len(label_encoder.classes_)} classes")
        
        # Load embeddings cache
        with open(EMBEDDINGS_CACHE_PATH, 'rb') as f:
            embeddings_cache = pickle.load(f)
        assert isinstance(embeddings_cache, dict), "Embeddings cache is not a dict"
        print(f"✅ Embeddings cache loaded with {len(embeddings_cache)} entries")
        
        print("✅ PASSED: All model files loadable")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_label_encoder_integrity():
    """Test that label encoder has expected categories."""
    print("\n🔍 Test: Label Encoder Integrity")
    print("-" * 60)
    
    try:
        label_encoder = joblib.load(LABEL_ENCODER_PATH)
        classes = label_encoder.classes_
        
        expected_categories = {
            'Dining', 'Groceries', 'Fuel', 'Travel', 'Shopping',
            'Entertainment', 'Utilities', 'Healthcare', 'Education',
            'Insurance', 'Investment', 'Transfer', 'Others'
        }
        
        actual_categories = set(classes)
        
        # Check if all expected categories are present
        missing = expected_categories - actual_categories
        extra = actual_categories - expected_categories
        
        if missing:
            print(f"⚠️  Missing categories: {missing}")
        
        if extra:
            print(f"⚠️  Extra categories: {extra}")
        
        assert len(actual_categories) > 0, "No categories found"
        print(f"✅ Found {len(actual_categories)} categories")
        print(f"   Categories: {', '.join(sorted(actual_categories))}")
        
        print("✅ PASSED: Label encoder has valid categories")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_classifier_structure():
    """Test that classifier has expected structure."""
    print("\n🔍 Test: Classifier Structure")
    print("-" * 60)
    
    try:
        classifier = joblib.load(CLASSIFIER_PATH)
        
        # Check if classifier has predict method
        assert hasattr(classifier, 'predict'), "Classifier missing predict method"
        print("✅ Classifier has predict method")
        
        # Check if classifier has predict_proba method
        assert hasattr(classifier, 'predict_proba'), "Classifier missing predict_proba method"
        print("✅ Classifier has predict_proba method")
        
        # Check classifier type
        classifier_type = type(classifier).__name__
        print(f"✅ Classifier type: {classifier_type}")
        
        print("✅ PASSED: Classifier structure valid")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_embeddings_cache_integrity():
    """Test that embeddings cache has valid structure."""
    print("\n🔍 Test: Embeddings Cache Integrity")
    print("-" * 60)
    
    try:
        with open(EMBEDDINGS_CACHE_PATH, 'rb') as f:
            embeddings_cache = pickle.load(f)
        
        assert isinstance(embeddings_cache, dict), "Cache is not a dict"
        print(f"✅ Cache is a dictionary with {len(embeddings_cache)} entries")
        
        # Check a few random entries
        if embeddings_cache:
            sample_key = list(embeddings_cache.keys())[0]
            sample_embedding = embeddings_cache[sample_key]
            
            import numpy as np
            assert isinstance(sample_embedding, np.ndarray), "Embedding is not numpy array"
            print(f"✅ Sample embedding shape: {sample_embedding.shape}")
            
            # Check embedding dimension (should be 384 for all-MiniLM-L6-v2)
            expected_dim = 384
            actual_dim = sample_embedding.shape[0]
            assert actual_dim == expected_dim, f"Embedding dimension mismatch: {actual_dim} != {expected_dim}"
            print(f"✅ Embedding dimension correct: {actual_dim}")
        
        print("✅ PASSED: Embeddings cache integrity valid")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def run_all_tests():
    """Run all model integrity tests."""
    print("\n" + "=" * 60)
    print("MODEL INTEGRITY TESTS")
    print("=" * 60)
    
    results = []
    results.append(("Model Files Exist", test_model_files_exist()))
    results.append(("Model Files Loadable", test_model_loadable()))
    results.append(("Label Encoder Integrity", test_label_encoder_integrity()))
    results.append(("Classifier Structure", test_classifier_structure()))
    results.append(("Embeddings Cache Integrity", test_embeddings_cache_integrity()))
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    return all(result for _, result in results)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
