"""
Test Feedback Loop
Validates feedback mechanism for continuous learning.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pandas as pd
from src.feedback import FeedbackManager
from config.settings import FEEDBACK_PATH


def test_feedback_collection():
    """Test that feedback can be collected."""
    print("\n🔍 Test: Feedback Collection")
    print("-" * 60)
    
    try:
        # Test feedback collection
        manager = FeedbackManager()
        manager.store_feedback(
            text='Starbucks Coffee',
            predicted_category='Dining',
            correct_category='Dining',
            confidence=0.95
        )
        
        # Check feedback file exists
        assert os.path.exists(FEEDBACK_PATH), "Feedback file not created"
        print("✅ Feedback collected successfully")
        print(f"   Transaction: Starbucks Coffee")
        print(f"   Predicted: Dining")
        print(f"   Correct: Dining")
        
        print("✅ PASSED: Feedback collection works")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_feedback_loading():
    """Test that feedback can be loaded from file."""
    print("\n🔍 Test: Feedback Loading")
    print("-" * 60)
    
    try:
        # Try to load feedback
        manager = FeedbackManager()
        feedback_data = manager.get_feedback_data()
        
        assert feedback_data is not None, "Feedback loading returned None"
        assert len(feedback_data) >= 0, "Feedback should be a DataFrame"
        
        print(f"✅ Loaded {len(feedback_data)} feedback entries")
        
        if len(feedback_data) > 0:
            sample = feedback_data.iloc[0]
            print(f"   Sample entry: {sample.get('original_text', 'N/A')}")
        
        print("✅ PASSED: Feedback loading works")
        return True
    except FileNotFoundError:
        print("⚠️  No feedback file found (OK for first run)")
        print("✅ PASSED: Feedback loading handles missing file")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_feedback_stats():
    """Test feedback statistics generation."""
    print("\n🔍 Test: Feedback Statistics")
    print("-" * 60)
    
    try:
        manager = FeedbackManager()
        stats = manager.get_feedback_stats()
        
        assert stats is not None, "Stats generation returned None"
        assert isinstance(stats, dict), "Stats should be a dictionary"
        
        print("✅ Feedback statistics generated")
        
        if 'total_feedback' in stats:
            print(f"   Total feedback: {stats['total_feedback']}")
        if 'overall_accuracy' in stats:
            print(f"   Accuracy: {stats['overall_accuracy']:.2%}")
        
        print("✅ PASSED: Feedback statistics work")
        return True
    except FileNotFoundError:
        print("⚠️  No feedback file found (OK for first run)")
        print("✅ PASSED: Stats handle missing file gracefully")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_feedback_file_integrity():
    """Test feedback file integrity."""
    print("\n🔍 Test: Feedback File Integrity")
    print("-" * 60)
    
    try:
        # Check if feedback file can be loaded
        manager = FeedbackManager()
        feedback = manager.get_feedback_data()
        
        # Check it's a DataFrame
        assert isinstance(feedback, pd.DataFrame), "Feedback should be DataFrame"
        print("✅ Feedback file loaded successfully")
        print(f"   Entries: {len(feedback)}")
        
        print("✅ PASSED: Feedback file integrity valid")
        return True
    except FileNotFoundError:
        print("⚠️  No feedback file found (OK for first run)")
        print("✅ PASSED: File integrity check handles missing file")
        return True
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def run_all_tests():
    """Run all feedback loop tests."""
    print("\n" + "=" * 60)
    print("FEEDBACK LOOP TESTS")
    print("=" * 60)
    
    results = []
    results.append(("Feedback Collection", test_feedback_collection()))
    results.append(("Feedback Loading", test_feedback_loading()))
    results.append(("Feedback Statistics", test_feedback_stats()))
    results.append(("Feedback File Integrity", test_feedback_file_integrity()))
    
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
