"""
Backend Structure Test
Verify all components are properly created
"""

import sys
from pathlib import Path

def test_backend_structure():
    """Test that all backend files exist"""
    print("🔍 Testing Backend Structure...")
    print("=" * 60)
    
    base_dir = Path(__file__).parent
    
    # Define expected structure
    expected_files = [
        # Config and core
        '.env',
        '.env.example',
        'app/__init__.py',
        'app/config.py',
        'app/db.py',
        'app/models.py',
        
        # Services
        'app/services/__init__.py',
        'app/services/transaction_service.py',
        'app/services/prediction_service.py',
        'app/services/feedback_service.py',
        'app/services/retrain_service.py',
        'app/services/insights_service.py',
        
        # Routes
        'app/routes/__init__.py',
        'app/routes/predict_routes.py',
        'app/routes/feedback_routes.py',
        'app/routes/retrain_routes.py',
        'app/routes/insights_routes.py',
        'app/routes/health_routes.py',
        
        # Utils
        'app/utils/__init__.py',
        'app/utils/text_cleaner.py',
        'app/utils/response_format.py',
        
        # Management
        'manage.py',
        'BACKEND_README.md'
    ]
    
    missing_files = []
    existing_files = []
    
    for file_path in expected_files:
        full_path = base_dir / file_path
        if full_path.exists():
            existing_files.append(file_path)
            print(f"✅ {file_path}")
        else:
            missing_files.append(file_path)
            print(f"❌ {file_path} - MISSING")
    
    print("\n" + "=" * 60)
    print(f"📊 Results:")
    print(f"  Total files: {len(expected_files)}")
    print(f"  Existing: {len(existing_files)}")
    print(f"  Missing: {len(missing_files)}")
    
    if missing_files:
        print(f"\n⚠️  Missing files:")
        for file_path in missing_files:
            print(f"    - {file_path}")
        return False
    else:
        print("\n✅ All backend files are present!")
        return True


def test_imports():
    """Test that all modules can be imported"""
    print("\n🔍 Testing Module Imports...")
    print("=" * 60)
    
    test_modules = [
        ('app.config', 'Config'),
        ('app.db', 'db'),
        ('app.models', 'Category'),
        ('app.models', 'Transaction'),
        ('app.models', 'Prediction'),
        ('app.services', 'TransactionService'),
        ('app.services', 'PredictionService'),
        ('app.services', 'FeedbackService'),
        ('app.services', 'RetrainService'),
        ('app.services', 'InsightsService'),
        ('app.utils', 'success_response'),
        ('app.utils', 'error_response')
    ]
    
    import_errors = []
    successful_imports = []
    
    for module_name, class_name in test_modules:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            successful_imports.append(f"{module_name}.{class_name}")
            print(f"✅ {module_name}.{class_name}")
        except Exception as e:
            import_errors.append((f"{module_name}.{class_name}", str(e)))
            print(f"❌ {module_name}.{class_name} - ERROR: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Import Results:")
    print(f"  Total imports: {len(test_modules)}")
    print(f"  Successful: {len(successful_imports)}")
    print(f"  Failed: {len(import_errors)}")
    
    if import_errors:
        print(f"\n⚠️  Import errors:")
        for import_path, error in import_errors:
            print(f"    - {import_path}: {error}")
        return False
    else:
        print("\n✅ All imports successful!")
        return True


def count_code_lines():
    """Count lines of code created"""
    print("\n📏 Counting Lines of Code...")
    print("=" * 60)
    
    base_dir = Path(__file__).parent
    app_dir = base_dir / 'app'
    
    python_files = list(app_dir.rglob('*.py'))
    python_files.append(base_dir / 'manage.py')
    
    total_lines = 0
    file_stats = []
    
    for py_file in python_files:
        try:
            with open(py_file, 'r') as f:
                lines = len(f.readlines())
                total_lines += lines
                rel_path = py_file.relative_to(base_dir)
                file_stats.append((str(rel_path), lines))
        except Exception as e:
            print(f"⚠️  Error reading {py_file}: {e}")
    
    # Sort by lines
    file_stats.sort(key=lambda x: x[1], reverse=True)
    
    print(f"\nTop 10 largest files:")
    for file_path, lines in file_stats[:10]:
        print(f"  {file_path:50s} {lines:5d} lines")
    
    print("\n" + "=" * 60)
    print(f"📊 Code Statistics:")
    print(f"  Total Python files: {len(python_files)}")
    print(f"  Total lines of code: {total_lines:,}")
    print(f"  Average lines per file: {total_lines // len(python_files)}")
    
    return total_lines


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("DhanMitra Backend - Structure Test")
    print("=" * 60 + "\n")
    
    # Test 1: File structure
    structure_ok = test_backend_structure()
    
    # Test 2: Imports (only if structure is OK)
    if structure_ok:
        imports_ok = test_imports()
    else:
        imports_ok = False
        print("\n⚠️  Skipping import tests due to missing files")
    
    # Test 3: Count code
    total_lines = count_code_lines()
    
    # Final summary
    print("\n" + "=" * 60)
    print("📋 FINAL SUMMARY")
    print("=" * 60)
    print(f"✅ File Structure: {'PASS' if structure_ok else 'FAIL'}")
    print(f"✅ Module Imports: {'PASS' if imports_ok else 'FAIL'}")
    print(f"📏 Total Code: {total_lines:,} lines")
    
    if structure_ok and imports_ok:
        print("\n🎉 Backend setup is COMPLETE and ready to use!")
        print("\nNext steps:")
        print("  1. Setup MySQL database: mysql -u root -p")
        print("     CREATE DATABASE dhanmitra;")
        print("  2. Update .env with your MySQL credentials")
        print("  3. Initialize database: python manage.py setup")
        print("  4. Run server: python -m app")
        return 0
    else:
        print("\n⚠️  Backend setup has issues. Please review errors above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
