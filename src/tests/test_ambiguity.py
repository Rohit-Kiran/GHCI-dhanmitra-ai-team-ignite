"""
Test Ambiguity Handling
Validates how model handles ambiguous merchants and low-confidence predictions.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.inference import InferenceEngine


def test_generic_merchant_names():
    """Test predictions for generic/ambiguous merchant names."""
    print("\n🔍 Test: Generic Merchant Names")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        test_cases = [
            'Store Purchase',
            'Payment',
            'Transaction',
            'Online Order',
            'Card Payment',
        ]
        
        for merchant in test_cases:
            try:
                result = engine.predict_category(merchant)
                category = result['predicted_category']
                confidence = result['confidence']
                
                print(f"✅ Generic '{merchant}' -> {category} ({confidence*100:.1f}% conf)")
                
                # Should still predict something, even if confidence is low
                assert category is not None, f"Got None category for '{merchant}'"
                assert category in engine.classifier.label_encoder.classes_, f"Invalid category: {category}"
                
            except Exception as e:
                print(f"❌ Failed on '{merchant}': {e}")
                return False
        
        print("✅ PASSED: Generic names handled, predictions made")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_ambiguous_keywords():
    """Test merchants with ambiguous keywords."""
    print("\n🔍 Test: Ambiguous Keywords")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        # These could be multiple categories
        test_cases = [
            ('Shell', ['Fuel', 'Shopping']),  # Shell petrol or Shell store?
            ('Metro', ['Travel', 'Shopping']),  # Metro train or Metro store?
            ('Apple', ['Shopping', 'Entertainment']),  # Apple products or Apple TV?
        ]
        
        for merchant, possible_categories in test_cases:
            try:
                result = engine.predict_category(merchant)
                category = result['predicted_category']
                confidence = result['confidence']
                
                # Check if prediction is one of the possible categories
                is_reasonable = category in possible_categories
                
                if is_reasonable:
                    print(f"✅ Ambiguous '{merchant}' -> {category} ({confidence*100:.1f}% conf) [reasonable]")
                else:
                    print(f"⚠️  Ambiguous '{merchant}' -> {category} ({confidence*100:.1f}% conf) [unexpected but ok]")
                
            except Exception as e:
                print(f"❌ Failed on '{merchant}': {e}")
                return False
        
        print("✅ PASSED: Ambiguous keywords handled without crashes")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_low_confidence_predictions():
    """Test that low confidence predictions are still valid."""
    print("\n🔍 Test: Low Confidence Predictions")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        # Test cases likely to have lower confidence
        test_cases = [
            'Random Text Here',
            'abcdef',
            'Test Merchant',
            'Unknown Store',
        ]
        
        for merchant in test_cases:
            try:
                result = engine.predict_category(merchant)
                category = result['predicted_category']
                confidence = result['confidence']
                all_probs = result['all_probabilities']
                
                # Verify structure
                assert category is not None, "Category is None"
                assert 0 <= confidence <= 1, f"Invalid confidence: {confidence}"
                assert isinstance(all_probs, dict), "all_probabilities not a dict"
                assert len(all_probs) > 0, "all_probabilities is empty"
                
                # Sum of all probabilities should be ~1.0
                prob_sum = sum(all_probs.values())
                assert 0.99 <= prob_sum <= 1.01, f"Probabilities don't sum to 1: {prob_sum}"
                
                print(f"✅ Low conf '{merchant}' -> {category} ({confidence*100:.1f}% conf)")
                
            except Exception as e:
                print(f"❌ Failed on '{merchant}': {e}")
                return False
        
        print("✅ PASSED: Low confidence predictions valid")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_overlapping_categories():
    """Test merchants that could belong to overlapping categories."""
    print("\n🔍 Test: Overlapping Categories")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        # Some merchants span multiple categories
        test_cases = [
            'Amazon Pantry',  # Could be Groceries or Shopping
            'Flipkart Grocery',  # Could be Groceries or Shopping
            'DMart Fashion',  # Could be Shopping or Groceries
            'BigBasket Electronics',  # Could be Shopping or Groceries
        ]
        
        for merchant in test_cases:
            try:
                result = engine.predict_category(merchant)
                category = result['predicted_category']
                confidence = result['confidence']
                all_probs = result['all_probabilities']
                
                # Get top 2 predictions
                top_2 = sorted(all_probs.items(), key=lambda x: x[1], reverse=True)[:2]
                
                print(f"✅ Overlapping '{merchant}'")
                print(f"   Top 2: {top_2[0][0]} ({top_2[0][1]*100:.1f}%), {top_2[1][0]} ({top_2[1][1]*100:.1f}%)")
                
                # Both top predictions should be reasonable
                assert category in ['Shopping', 'Groceries'], f"Unexpected category: {category}"
                
            except Exception as e:
                print(f"❌ Failed on '{merchant}': {e}")
                return False
        
        print("✅ PASSED: Overlapping categories handled reasonably")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_confidence_calibration():
    """Test that confidence scores are properly calibrated."""
    print("\n🔍 Test: Confidence Calibration")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        # Clear merchants should have high confidence
        high_confidence_cases = [
            ('Netflix Subscription', 'Entertainment', 0.9),
            ('IOCL Petrol', 'Fuel', 0.95),
            ('Starbucks Coffee', 'Dining', 0.7),
        ]
        
        for merchant, expected_cat, min_conf in high_confidence_cases:
            result = engine.predict_category(merchant)
            category = result['predicted_category']
            confidence = result['confidence']
            
            assert category == expected_cat, f"Expected {expected_cat}, got {category}"
            assert confidence >= min_conf, f"Confidence too low: {confidence} < {min_conf}"
            
            print(f"✅ High conf: '{merchant}' -> {category} ({confidence*100:.1f}%)")
        
        print("✅ PASSED: Confidence properly calibrated for clear cases")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def run_all_tests():
    """Run all ambiguity handling tests."""
    print("\n" + "=" * 60)
    print("AMBIGUITY HANDLING TESTS")
    print("=" * 60)
    
    results = []
    results.append(("Generic Merchant Names", test_generic_merchant_names()))
    results.append(("Ambiguous Keywords", test_ambiguous_keywords()))
    results.append(("Low Confidence Predictions", test_low_confidence_predictions()))
    results.append(("Overlapping Categories", test_overlapping_categories()))
    results.append(("Confidence Calibration", test_confidence_calibration()))
    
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
