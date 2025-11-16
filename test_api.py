#!/usr/bin/env python3
"""
Backend API Test Script
Tests all endpoints without requiring database setup
"""

import requests
import json
import time
from datetime import datetime


BASE_URL = "http://localhost:5000/api"


def print_test(name, passed, details=""):
    """Print test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {name}")
    if details:
        print(f"     {details}")


def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        passed = response.status_code == 200
        print_test("Health Check", passed)
        return passed
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_ping():
    """Test ping endpoint"""
    print("\n" + "="*60)
    print("TEST 2: Ping")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/ping", timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        passed = response.status_code == 200 and response.json().get('success')
        print_test("Ping", passed)
        return passed
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_predict():
    """Test prediction endpoint"""
    print("\n" + "="*60)
    print("TEST 3: Transaction Prediction")
    print("="*60)
    
    payload = {
        "user_id": "test_user_123",
        "description": "STARBUCKS COFFEE #12345 NEW YORK",
        "amount": 5.75,
        "currency": "USD"
    }
    
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            passed = (
                data.get('success') and
                'predicted_category' in data.get('data', {})
            )
            if passed:
                category = data['data']['predicted_category']
                confidence = data['data']['confidence']
                print_test("Prediction", True, f"Category: {category}, Confidence: {confidence:.2%}")
            else:
                print_test("Prediction", False, "Missing required fields")
            return passed
        else:
            print_test("Prediction", False, f"HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_batch_predict():
    """Test batch prediction endpoint"""
    print("\n" + "="*60)
    print("TEST 4: Batch Prediction")
    print("="*60)
    
    payload = {
        "user_id": "test_user_123",
        "transactions": [
            {
                "description": "UBER TRIP TO AIRPORT",
                "amount": 45.50,
                "currency": "USD"
            },
            {
                "description": "WALMART GROCERY SHOPPING",
                "amount": 123.45,
                "currency": "USD"
            },
            {
                "description": "NETFLIX SUBSCRIPTION",
                "amount": 15.99,
                "currency": "USD"
            }
        ]
    }
    
    print(f"Payload: {len(payload['transactions'])} transactions")
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict/batch",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15
        )
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Summary:")
            print(f"  Total: {data['data']['total']}")
            print(f"  Successful: {data['data']['successful']}")
            print(f"  Failed: {data['data']['failed']}")
            
            passed = data.get('success') and data['data']['successful'] > 0
            print_test("Batch Prediction", passed)
            return passed
        else:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            print_test("Batch Prediction", False)
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_validation_errors():
    """Test input validation"""
    print("\n" + "="*60)
    print("TEST 5: Input Validation")
    print("="*60)
    
    # Missing required fields
    invalid_payload = {
        "user_id": "test_user"
        # Missing description and amount
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=invalid_payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        # Should return 400 Bad Request
        passed = response.status_code == 400 and not response.json().get('success')
        print_test("Validation Error Handling", passed, "Correctly rejected invalid input")
        return passed
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_feedback():
    """Test feedback endpoint"""
    print("\n" + "="*60)
    print("TEST 6: Feedback Submission")
    print("="*60)
    
    payload = {
        "transaction_id": 1,
        "corrected_category_id": 2,
        "user_id": "test_user_123",
        "note": "This should be Transportation, not Food"
    }
    
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/feedback",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        # May fail if transaction doesn't exist, but endpoint should respond
        passed = response.status_code in [200, 404]
        print_test("Feedback Endpoint", passed, "Endpoint responding correctly")
        return passed
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_insights():
    """Test insights endpoint"""
    print("\n" + "="*60)
    print("TEST 7: User Insights")
    print("="*60)
    
    try:
        response = requests.get(
            f"{BASE_URL}/insights",
            params={"user_id": "test_user_123"},
            timeout=5
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        passed = response.status_code == 200
        print_test("Insights Endpoint", passed)
        return passed
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def run_all_tests():
    """Run all API tests"""
    print("\n" + "="*60)
    print("DhanMitra Backend API Test Suite")
    print("="*60)
    print(f"Testing server at: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if server is running
    print("\n🔍 Checking server availability...")
    try:
        response = requests.get(f"{BASE_URL}/ping", timeout=2)
        print("✅ Server is running!")
    except:
        print("❌ Server is not responding!")
        print("\nPlease start the server first:")
        print("  python -m app")
        return
    
    # Run tests
    results = []
    
    results.append(("Health Check", test_health()))
    results.append(("Ping", test_ping()))
    results.append(("Transaction Prediction", test_predict()))
    results.append(("Batch Prediction", test_batch_predict()))
    results.append(("Input Validation", test_validation_errors()))
    results.append(("Feedback Submission", test_feedback()))
    results.append(("User Insights", test_insights()))
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "="*60)
    print(f"Results: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("🎉 All tests passed!")
    elif passed_count > 0:
        print(f"⚠️  {total_count - passed_count} test(s) failed")
    else:
        print("❌ All tests failed - check server and database connection")
    
    print("="*60)


if __name__ == "__main__":
    run_all_tests()
