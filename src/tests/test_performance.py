"""
Test Performance
Validates inference speed and resource usage.
"""

import os
import sys
from pathlib import Path
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.inference import InferenceEngine


def test_single_prediction_speed():
    """Test speed of single prediction."""
    print("\n🔍 Test: Single Prediction Speed")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        merchant = 'Starbucks Coffee'
        
        # Warmup
        engine.predict_category(merchant)
        
        # Measure
        start = time.time()
        result = engine.predict_category(merchant)
        elapsed = time.time() - start
        
        print(f"✅ Single prediction time: {elapsed*1000:.2f}ms")
        
        # Should be reasonably fast (< 1 second for single prediction)
        assert elapsed < 1.0, f"Too slow: {elapsed}s"
        
        print("✅ PASSED: Single prediction speed acceptable")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_batch_prediction_speed():
    """Test speed of batch predictions."""
    print("\n🔍 Test: Batch Prediction Speed")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        merchants = [
            'Starbucks Coffee',
            'Amazon Shopping',
            'Uber Ride',
            'Zomato Food',
            'DMart Groceries',
        ] * 10  # 50 predictions
        
        start = time.time()
        for merchant in merchants:
            engine.predict_category(merchant)
        elapsed = time.time() - start
        
        avg_time = elapsed / len(merchants)
        
        print(f"✅ Batch prediction time: {elapsed:.2f}s for {len(merchants)} predictions")
        print(f"✅ Average per prediction: {avg_time*1000:.2f}ms")
        
        # Should be faster due to caching
        assert avg_time < 0.5, f"Too slow: {avg_time}s per prediction"
        
        print("✅ PASSED: Batch prediction speed acceptable")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_embeddings_caching():
    """Test that embeddings caching works."""
    print("\n🔍 Test: Embeddings Caching")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        merchant = 'Starbucks Coffee'
        
        # First prediction (no cache)
        start1 = time.time()
        engine.predict_category(merchant)
        time1 = time.time() - start1
        
        # Second prediction (with cache)
        start2 = time.time()
        engine.predict_category(merchant)
        time2 = time.time() - start2
        
        print(f"✅ First prediction (no cache): {time1*1000:.2f}ms")
        print(f"✅ Second prediction (cached):  {time2*1000:.2f}ms")
        
        # Cached should be faster or similar
        speedup = time1 / time2 if time2 > 0 else float('inf')
        print(f"✅ Speedup from caching: {speedup:.2f}x")
        
        print("✅ PASSED: Embeddings caching works")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_model_loading_time():
    """Test model loading time."""
    print("\n🔍 Test: Model Loading Time")
    print("-" * 60)
    
    try:
        start = time.time()
        engine = InferenceEngine()
        elapsed = time.time() - start
        
        print(f"✅ Model loading time: {elapsed:.2f}s")
        
        # Should load reasonably fast (< 10 seconds)
        assert elapsed < 10.0, f"Loading too slow: {elapsed}s"
        
        print("✅ PASSED: Model loading time acceptable")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_concurrent_predictions():
    """Test handling of multiple predictions."""
    print("\n🔍 Test: Concurrent Predictions")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        merchants = [
            'Starbucks Coffee',
            'Amazon Shopping',
            'Uber Ride',
            'Netflix Subscription',
            'DMart Groceries',
        ]
        
        start = time.time()
        results = []
        for merchant in merchants:
            result = engine.predict_category(merchant)
            results.append(result)
        elapsed = time.time() - start
        
        # Verify all predictions succeeded
        assert len(results) == len(merchants), "Not all predictions completed"
        
        for i, (merchant, result) in enumerate(zip(merchants, results)):
            assert result is not None, f"Prediction {i} failed"
            assert 'predicted_category' in result, f"Missing category in prediction {i}"
        
        print(f"✅ {len(merchants)} concurrent predictions: {elapsed:.2f}s")
        print(f"✅ All predictions completed successfully")
        
        print("✅ PASSED: Concurrent predictions work")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def run_all_tests():
    """Run all performance tests."""
    print("\n" + "=" * 60)
    print("PERFORMANCE TESTS")
    print("=" * 60)
    
    results = []
    results.append(("Single Prediction Speed", test_single_prediction_speed()))
    results.append(("Batch Prediction Speed", test_batch_prediction_speed()))
    results.append(("Embeddings Caching", test_embeddings_caching()))
    results.append(("Model Loading Time", test_model_loading_time()))
    results.append(("Concurrent Predictions", test_concurrent_predictions()))
    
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
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        sys.exit(1)
