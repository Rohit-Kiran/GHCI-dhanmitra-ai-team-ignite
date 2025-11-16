"""
Test Full Pipeline
End-to-end integration test of the entire system.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.preprocess import clean_description
from src.category_mapper import map_category, remap_dataset
from src.synthetic_data_generator import generate_synthetic_examples
from src.inference import InferenceEngine
from src.explainability import ExplainabilityEngine
from src.model import TransactionClassifier
from config.settings import MODEL_DIR


def test_preprocessing_pipeline():
    """Test preprocessing pipeline."""
    print("\n🔍 Test: Preprocessing Pipeline")
    print("-" * 60)
    
    try:
        test_texts = [
            ('fraud starbucks coffee GPay/123456', 'starbucks coffee'),
            ('  AMAZON  Shopping  UPI:REF789  ', 'amazon shopping'),
            ('uber ride to airport TXN456', 'uber ride airport'),
        ]
        
        for original, expected_contains in test_texts:
            cleaned = clean_description(original)
            
            # Should remove fraud, UPI refs, normalize case/spacing
            assert 'fraud' not in cleaned.lower(), f"Fraud not removed: {cleaned}"
            assert 'gpay' not in cleaned.lower(), f"GPay not removed: {cleaned}"
            # UPI pattern (with numbers) should be removed
            assert 'upi:ref' not in cleaned.lower() and 'upi/12' not in cleaned.lower(), f"UPI pattern not removed: {cleaned}"
            assert cleaned == cleaned.strip(), f"Not stripped: '{cleaned}'"
            # Check expected content is present
            assert expected_contains.split()[0] in cleaned.lower(), f"Expected '{expected_contains}' elements in '{cleaned}'"
            
            print(f"✅ '{original}' -> '{cleaned}'")
        
        print("✅ PASSED: Preprocessing pipeline works")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_category_remapping_pipeline():
    """Test category remapping pipeline."""
    print("\n🔍 Test: Category Remapping Pipeline")
    print("-" * 60)
    
    try:
        texts = ['starbucks', 'amazon', 'shell petrol']
        labels = ['food_dining', 'shopping_pos', 'gas_transport']
        
        remapped_texts, remapped_labels = remap_dataset(texts, labels)
        
        expected = ['Dining', 'Shopping', 'Fuel']
        
        for i, (text, orig, remap, exp) in enumerate(zip(texts, labels, remapped_labels, expected)):
            assert remap == exp, f"Remapping failed: {orig} -> {remap} (expected {exp})"
            print(f"✅ {orig} -> {remap}")
        
        print("✅ PASSED: Category remapping pipeline works")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_synthetic_data_pipeline():
    """Test synthetic data generation pipeline."""
    print("\n🔍 Test: Synthetic Data Pipeline")
    print("-" * 60)
    
    try:
        texts, labels = generate_synthetic_examples(num_samples=50, augmentation_factor=2)
        
        assert len(texts) > 0, "No synthetic data generated"
        assert len(texts) == len(labels), "Text/label count mismatch"
        
        print(f"✅ Generated {len(texts)} synthetic examples")
        
        # Check variety
        unique_labels = set(labels)
        print(f"✅ Categories represented: {len(unique_labels)}")
        
        # Sample
        for i in range(min(3, len(texts))):
            print(f"   {i+1}. [{labels[i]}] {texts[i]}")
        
        print("✅ PASSED: Synthetic data generation works")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_end_to_end_prediction():
    """Test end-to-end prediction pipeline."""
    print("\n🔍 Test: End-to-End Prediction")
    print("-" * 60)
    
    try:
        engine = InferenceEngine()
        
        # Raw input -> Prediction
        raw_inputs = [
            'fraud starbucks coffee GPay/123456',
            'AMAZON Shopping UPI:REF789',
            'uber ride to airport',
        ]
        
        expected_categories = ['Dining', 'Shopping', 'Travel']
        
        for raw, expected in zip(raw_inputs, expected_categories):
            result = engine.predict_category(raw)
            category = result['predicted_category']
            
            assert category == expected, f"Expected {expected}, got {category} for '{raw}'"
            print(f"✅ '{raw}' -> {category}")
        
        print("✅ PASSED: End-to-end prediction works")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_inference_with_explanation():
    """Test inference with explanation generation."""
    print("\n🔍 Test: Inference + Explanation")
    print("-" * 60)
    
    try:
        merchant = 'Starbucks Coffee'
        
        # Get prediction
        engine = InferenceEngine()
        prediction = engine.predict_category(merchant)
        
        # Get explanation
        classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
        classifier.load()
        explainer = ExplainabilityEngine(classifier)
        explanation = explainer.explain_logistic_regression(merchant)
        
        # Verify consistency
        assert prediction['predicted_category'] == explanation['predicted_category'], \
            "Prediction and explanation category mismatch"
        
        print(f"✅ Prediction: {prediction['predicted_category']} ({prediction['confidence']:.2%})")
        print(f"✅ Explanation: {explanation['predicted_category']} ({explanation['confidence']:.2%})")
        print(f"✅ Categories match: {prediction['predicted_category']}")
        
        print("✅ PASSED: Inference + explanation consistent")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_full_workflow():
    """Test complete workflow: raw input -> cleaned -> predicted -> explained."""
    print("\n🔍 Test: Full Workflow")
    print("-" * 60)
    
    try:
        raw_text = 'fraud STARBUCKS Coffee   GPay/987654  '
        
        # Step 1: Preprocess
        cleaned = clean_description(raw_text)
        print(f"✅ Step 1 (Preprocess): '{raw_text}' -> '{cleaned}'")
        
        # Step 2: Predict
        engine = InferenceEngine()
        prediction = engine.predict_category(cleaned)
        print(f"✅ Step 2 (Predict): '{cleaned}' -> {prediction['predicted_category']} ({prediction['confidence']:.2%})")
        
        # Step 3: Explain
        classifier = TransactionClassifier(model_dir=str(MODEL_DIR))
        classifier.load()
        explainer = ExplainabilityEngine(classifier)
        explanation = explainer.explain_logistic_regression(cleaned)
        print(f"✅ Step 3 (Explain): Generated explanation for {explanation['predicted_category']}")
        
        # Verify end result
        assert prediction['predicted_category'] == 'Dining', f"Expected Dining, got {prediction['predicted_category']}"
        assert prediction['confidence'] > 0.5, f"Low confidence: {prediction['confidence']}"
        
        print("✅ PASSED: Full workflow completed successfully")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def run_all_tests():
    """Run all full pipeline tests."""
    print("\n" + "=" * 60)
    print("FULL PIPELINE TESTS")
    print("=" * 60)
    
    results = []
    results.append(("Preprocessing Pipeline", test_preprocessing_pipeline()))
    results.append(("Category Remapping Pipeline", test_category_remapping_pipeline()))
    results.append(("Synthetic Data Pipeline", test_synthetic_data_pipeline()))
    results.append(("End-to-End Prediction", test_end_to_end_prediction()))
    results.append(("Inference + Explanation", test_inference_with_explanation()))
    results.append(("Full Workflow", test_full_workflow()))
    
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
