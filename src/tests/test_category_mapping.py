"""
Test Category Mapping
Validates category remapping from synthetic to real-world categories.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.category_mapper import map_category, get_all_real_world_categories, remap_dataset


def test_basic_mapping():
    """Test basic category mapping."""
    print("\n🔍 Test: Basic Category Mapping")
    print("-" * 60)
    
    try:
        test_cases = [
            ('food_dining', 'Dining'),
            ('grocery_pos', 'Groceries'),
            ('shopping_pos', 'Shopping'),
            ('entertainment', 'Entertainment'),
            ('health_fitness', 'Healthcare'),
            ('travel', 'Travel'),
        ]
        
        for synthetic, expected in test_cases:
            result = map_category(synthetic)
            assert result == expected, f"Mapping failed: {synthetic} -> {result} (expected {expected})"
            print(f"✅ {synthetic:20s} -> {result}")
        
        print("✅ PASSED: Basic category mapping works")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_disambiguation():
    """Test context-aware disambiguation (gas_transport)."""
    print("\n🔍 Test: Context-Aware Disambiguation")
    print("-" * 60)
    
    try:
        # gas_transport with fuel keywords -> Fuel
        result = map_category('gas_transport', 'shell petrol station')
        assert result == 'Fuel', f"Expected Fuel, got {result}"
        print(f"✅ gas_transport + 'shell petrol' -> {result}")
        
        result = map_category('gas_transport', 'iocl fuel pump')
        assert result == 'Fuel', f"Expected Fuel, got {result}"
        print(f"✅ gas_transport + 'iocl fuel' -> {result}")
        
        # gas_transport with travel keywords -> Travel
        result = map_category('gas_transport', 'uber ride to airport')
        assert result == 'Travel', f"Expected Travel, got {result}"
        print(f"✅ gas_transport + 'uber ride' -> {result}")
        
        result = map_category('gas_transport', 'ola cab service')
        assert result == 'Travel', f"Expected Travel, got {result}"
        print(f"✅ gas_transport + 'ola cab' -> {result}")
        
        # gas_transport without context -> Travel (default)
        result = map_category('gas_transport', 'unknown merchant')
        assert result == 'Travel', f"Expected Travel, got {result}"
        print(f"✅ gas_transport + ambiguous -> {result} (default)")
        
        print("✅ PASSED: Disambiguation works correctly")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_edge_cases():
    """Test edge cases in category mapping."""
    print("\n🔍 Test: Edge Cases")
    print("-" * 60)
    
    try:
        # Unknown category -> Others
        result = map_category('unknown_category')
        assert result == 'Others', f"Expected Others for unknown category, got {result}"
        print(f"✅ unknown_category -> {result}")
        
        # Empty string
        result = map_category('')
        assert result == 'Others', f"Expected Others for empty string, got {result}"
        print(f"✅ empty string -> {result}")
        
        # Case insensitivity
        result = map_category('FOOD_DINING')
        assert result == 'Dining', f"Expected Dining for uppercase, got {result}"
        print(f"✅ FOOD_DINING (uppercase) -> {result}")
        
        result = map_category('Shopping_Pos')
        assert result == 'Shopping', f"Expected Shopping for mixed case, got {result}"
        print(f"✅ Shopping_Pos (mixed) -> {result}")
        
        print("✅ PASSED: Edge cases handled correctly")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_real_world_categories():
    """Test that all real-world categories are valid."""
    print("\n🔍 Test: Real-World Categories List")
    print("-" * 60)
    
    try:
        categories = get_all_real_world_categories()
        
        assert isinstance(categories, list), "Categories should be a list"
        assert len(categories) > 0, "Categories list is empty"
        
        expected_categories = {
            'Dining', 'Groceries', 'Fuel', 'Travel', 'Shopping',
            'Entertainment', 'Utilities', 'Healthcare', 'Education',
            'Insurance', 'Investment', 'Transfer', 'Others'
        }
        
        actual_set = set(categories)
        assert actual_set == expected_categories, f"Category mismatch: {actual_set} != {expected_categories}"
        
        print(f"✅ Found {len(categories)} real-world categories")
        print(f"   Categories: {', '.join(categories)}")
        
        print("✅ PASSED: Real-world categories valid")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_batch_remapping():
    """Test batch remapping of dataset."""
    print("\n🔍 Test: Batch Dataset Remapping")
    print("-" * 60)
    
    try:
        # Sample dataset
        texts = [
            'starbucks coffee',
            'amazon shopping',
            'shell petrol',
            'uber ride',
            'dmart groceries'
        ]
        
        labels = [
            'food_dining',
            'shopping_pos',
            'gas_transport',
            'gas_transport',
            'grocery_pos'
        ]
        
        remapped_texts, remapped_labels = remap_dataset(texts, labels)
        
        assert len(remapped_texts) == len(texts), "Text count mismatch"
        assert len(remapped_labels) == len(labels), "Label count mismatch"
        
        expected = ['Dining', 'Shopping', 'Fuel', 'Travel', 'Groceries']
        
        for i, (text, orig, remap, exp) in enumerate(zip(texts, labels, remapped_labels, expected)):
            assert remap == exp, f"Remapping failed: {orig} -> {remap} (expected {exp})"
            print(f"✅ {orig:20s} + '{text}' -> {remap}")
        
        print("✅ PASSED: Batch remapping works correctly")
        return True
    except AssertionError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def run_all_tests():
    """Run all category mapping tests."""
    print("\n" + "=" * 60)
    print("CATEGORY MAPPING TESTS")
    print("=" * 60)
    
    results = []
    results.append(("Basic Mapping", test_basic_mapping()))
    results.append(("Disambiguation", test_disambiguation()))
    results.append(("Edge Cases", test_edge_cases()))
    results.append(("Real-World Categories", test_real_world_categories()))
    results.append(("Batch Remapping", test_batch_remapping()))
    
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
