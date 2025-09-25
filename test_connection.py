#!/usr/bin/env python3
"""
Test script to verify MongoDB Atlas connection and basic functionality
"""

import os
from dotenv import load_dotenv
from database import db
from datetime import datetime

# Load environment variables
load_dotenv()

def test_connection():
    """Test MongoDB Atlas connection"""
    print("Testing MongoDB Atlas connection...")
    
    try:
        # Test basic connection
        test_user = db.get_user_by_email("test@example.com")
        print("✓ MongoDB Atlas connection successful!")
        return True
    except Exception as e:
        print(f"✗ MongoDB Atlas connection failed: {e}")
        return False

def test_user_operations():
    """Test user creation and retrieval"""
    print("\nTesting user operations...")
    
    try:
        # Test user creation
        test_email = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}@example.com"
        user_id = db.create_user("Test User", test_email, "testpassword123")
        print(f"✓ Created test user: {test_email}")
        
        # Test user retrieval
        user = db.get_user_by_email(test_email)
        if user:
            print(f"✓ Retrieved user: {user['fullname']}")
        else:
            print("✗ Failed to retrieve user")
            return False
        
        # Test user verification
        verified_user = db.verify_user(test_email, "testpassword123")
        if verified_user:
            print("✓ User verification successful")
        else:
            print("✗ User verification failed")
            return False
        
        # Clean up test user
        # Note: In a real application, you might want to keep test data
        # or implement a proper cleanup method
        
        return True
        
    except Exception as e:
        print(f"✗ User operations test failed: {e}")
        return False

def test_prediction_operations():
    """Test prediction operations"""
    print("\nTesting prediction operations...")
    
    try:
        # Create a test user for predictions
        test_email = f"pred_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}@example.com"
        user_id = db.create_user("Prediction Test User", test_email, "testpassword123")
        
        # Test prediction saving
        pred_id = db.save_prediction(str(user_id), "Rice")
        print(f"✓ Saved prediction: Rice")
        
        # Test prediction retrieval
        predictions = db.get_user_predictions(str(user_id))
        if predictions:
            print(f"✓ Retrieved {len(predictions)} predictions")
            for pred in predictions:
                print(f"  - {pred['crop']} on {pred['date']}")
        else:
            print("✗ Failed to retrieve predictions")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Prediction operations test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("RootLogic MongoDB Atlas Connection Test")
    print("=" * 40)
    
    # Check environment variables
    mongodb_uri = os.getenv('MONGODB_URI')
    database_name = os.getenv('DATABASE_NAME')
    
    if not mongodb_uri:
        print("✗ MONGODB_URI not found in environment variables")
        print("Please create a .env file with your MongoDB Atlas connection string")
        return
    
    if not database_name:
        print("⚠ DATABASE_NAME not found, using default: rootlogic")
    
    print(f"✓ Environment variables loaded")
    print(f"  - Database: {database_name or 'rootlogic'}")
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    if test_connection():
        tests_passed += 1
    
    if test_user_operations():
        tests_passed += 1
    
    if test_prediction_operations():
        tests_passed += 1
    
    # Summary
    print("\n" + "=" * 40)
    print(f"Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Your MongoDB Atlas setup is working correctly.")
        print("You can now run your Flask application with: python app.py")
    else:
        print("⚠ Some tests failed. Please check your MongoDB Atlas configuration.")
        print("Refer to README_MONGODB_SETUP.md for setup instructions.")

if __name__ == "__main__":
    main() 
    