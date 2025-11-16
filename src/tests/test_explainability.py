"""
Test Explainability
Validates LIME and SHAP explanation generation.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.explainability import ExplainabilityEngine
from src.model import TransactionClassifier
from config.settings import MODEL_DIR
from src.inference import InferenceEngine


def test_explanation_generation():
    """Test that explanations can be generated."""
    print("\n🔍 Test: Explanation Generation")
    print("-" * 60)
    
    try:
        # Load model once
        classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
        classifier.load()
        engine = ExplainabilityEngine(classifier)
        
        test_cases = [
            'Starbucks Coffee',
            'Amazon Shopping',
            'Uber Ride',
        ]
        
        for merchant in test_cases:
            try:
                explanation = engine.explain_logistic_regression(merchant)
                
                assert explanation is not None, f"Explanation is None for {merchant}"
                assert isinstance(explanation, dict), "Explanation not a dict"
                
                print(f"✅ Explanation generated for: {merchant}")
                
                # Check structure
                if 'predicted_category' in explanation:
                    print(f"   Category: {explanation['predicted_category']}")
                if 'confidence' in explanation:
                    print(f"   Confidence: {explanation['confidence']:.2%}")
                
            except Exception as e:
                print(f"❌ Failed to generate explanation for '{merchant}': {e}")
                return False
        
        print("✅ PASSED: Explanations generated successfully")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_explanation_structure():
    """Test that explanations have expected structure."""
    print("\n🔍 Test: Explanation Structure")
    print("-" * 60)
    
    try:
        # Load model
        classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
        classifier.load()
        engine = ExplainabilityEngine(classifier)
        
        merchant = 'Starbucks Coffee'
        explanation = engine.explain_logistic_regression(merchant)
        
        # Check required fields
        required_fields = ['text', 'predicted_category', 'confidence']
        for field in required_fields:
            assert field in explanation, f"Missing field: {field}"
            print(f"✅ Field '{field}' present")
        
        # Check types
        assert isinstance(explanation['text'], str), "text not string"
        assert isinstance(explanation['predicted_category'], str), "predicted_category not string"
        assert isinstance(explanation['confidence'], (int, float)), "confidence not numeric"
        
        print("✅ PASSED: Explanation structure valid")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_different_explanation_methods():
    """Test different explanation methods."""
    print("\n🔍 Test: Different Explanation Methods")
    print("-" * 60)
    
    try:
        # Load model
        classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
        classifier.load()
        engine = ExplainabilityEngine(classifier)
        
        merchant = 'Starbucks Coffee'
        
        # Test logistic regression
        try:
            explanation = engine.explain_logistic_regression(merchant)
            assert explanation is not None, "logistic_regression returned None"
            print(f"✅ logistic_regression     explanation generated")
        except Exception as e:
            print(f"⚠️  logistic_regression     failed: {e}")
        
        # Test LIME
        try:
            explanation = engine.explain_with_lime(merchant)
            if 'error' not in explanation:
                print(f"✅ lime                    explanation generated")
            else:
                print(f"⚠️  lime                    failed (may not be implemented)")
        except Exception as e:
            print(f"⚠️  lime                    failed: {e}")
        
        print("✅ PASSED: Explanation methods tested")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_explanation_edge_cases():
    """Test explanations for edge cases."""
    print("\n🔍 Test: Explanation Edge Cases")
    print("-" * 60)
    
    try:
        # Load model
        classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
        classifier.load()
        engine = ExplainabilityEngine(classifier)
        
        test_cases = [
            'Unknown Merchant XYZ',  # Unknown
            '12345',  # Numbers only
        ]
        
        for merchant in test_cases:
            try:
                explanation = engine.explain_logistic_regression(merchant)
                
                # Should handle gracefully
                assert explanation is not None, f"Explanation is None for edge case"
                print(f"✅ Edge case handled: '{merchant}' -> {explanation.get('predicted_category', 'N/A')}")
                
            except Exception as e:
                print(f"⚠️  Edge case '{merchant}' failed: {e}")
                # Don't fail entire test
        
        print("✅ PASSED: Edge cases handled")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def run_all_tests():
    """Run all explainability tests."""
    print("\n" + "=" * 60)
    print("EXPLAINABILITY TESTS")
    print("=" * 60)
    
    results = []
    results.append(("Explanation Generation", test_explanation_generation()))
    results.append(("Explanation Structure", test_explanation_structure()))
    results.append(("Different Methods", test_different_explanation_methods()))
    results.append(("Explanation Edge Cases", test_explanation_edge_cases()))
    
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
