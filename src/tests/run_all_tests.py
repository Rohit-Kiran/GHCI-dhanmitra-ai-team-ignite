#!/usr/bin/env python3
"""
Master Test Runner
Executes all test suites and provides comprehensive summary.
"""

import os
import sys
from pathlib import Path
import importlib.util

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def load_and_run_test_module(test_file):
    """Load and run a test module."""
    module_name = test_file.stem
    spec = importlib.util.spec_from_file_location(module_name, test_file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    
    if hasattr(module, 'run_all_tests'):
        return module.run_all_tests()
    return False


def main():
    """Run all test suites."""
    print("\n" + "=" * 80)
    print(" " * 20 + "DHANMITRA AI - COMPREHENSIVE TEST SUITE")
    print("=" * 80)
    
    tests_dir = Path(__file__).parent
    
    # Test files in order
    test_files = [
        'test_model_integrity.py',
        'test_category_mapping.py',
        'test_real_world_predictions.py',
        'test_edge_cases.py',
        'test_ambiguity.py',
        'test_feedback_loop.py',
        'test_explainability.py',
        'test_performance.py',
        'test_full_pipeline.py',
    ]
    
    results = {}
    
    for test_file in test_files:
        test_path = tests_dir / test_file
        
        if not test_path.exists():
            print(f"\n⚠️  WARNING: Test file not found: {test_file}")
            results[test_file] = False
            continue
        
        try:
            print(f"\n{'=' * 80}")
            print(f"Running: {test_file}")
            print('=' * 80)
            
            success = load_and_run_test_module(test_path)
            results[test_file] = success
            
            if success:
                print(f"\n✅ {test_file}: ALL TESTS PASSED")
            else:
                print(f"\n❌ {test_file}: SOME TESTS FAILED")
                
        except Exception as e:
            print(f"\n❌ ERROR running {test_file}: {e}")
            import traceback
            traceback.print_exc()
            results[test_file] = False
    
    # Final Summary
    print("\n" + "=" * 80)
    print(" " * 30 + "FINAL SUMMARY")
    print("=" * 80)
    
    passed_suites = sum(1 for success in results.values() if success)
    total_suites = len(results)
    
    print(f"\nTest Suites: {passed_suites}/{total_suites} passed\n")
    
    # Detailed results
    for test_file, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_file}")
    
    # Overall result
    print("\n" + "=" * 80)
    if passed_suites == total_suites:
        print("🎉 ALL TEST SUITES PASSED - SYSTEM READY FOR DEPLOYMENT")
        print("=" * 80)
        return 0
    else:
        print(f"⚠️  {total_suites - passed_suites} TEST SUITE(S) FAILED - REVIEW REQUIRED")
        print("=" * 80)
        return 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test execution interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
