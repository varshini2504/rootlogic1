#!/usr/bin/env python3
"""
Simple MongoDB Atlas connection test script
"""

import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_mongodb_connection():
    """Test MongoDB Atlas connection with different configurations"""
    
    print("🔍 Testing MongoDB Atlas Connection...")
    print("=" * 50)
    
    # Get connection string from environment
    mongodb_uri = os.getenv('MONGODB_URI', 'mongodb+srv://varshini:varshini123@cluster0.limwip7.mongodb.net/rootlogic?retryWrites=true&w=majority')
    
    print(f"Connection String: {mongodb_uri[:50]}...")
    print()
    
    # Test 1: Basic connection with TLS
    print("Test 1: Basic connection with TLS")
    try:
        client = MongoClient(mongodb_uri, tls=True, tlsAllowInvalidCertificates=True)
        client.admin.command('ping')
        print("✅ Connection successful!")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
    
    # Test 2: Connection without TLS
    print("\nTest 2: Connection without TLS")
    try:
        # Remove TLS from URI
        uri_no_tls = mongodb_uri.replace('mongodb+srv://', 'mongodb://')
        client = MongoClient(uri_no_tls)
        client.admin.command('ping')
        print("✅ Connection successful!")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
    
    # Test 3: Connection with different timeout
    print("\nTest 3: Connection with extended timeout")
    try:
        client = MongoClient(mongodb_uri, 
                           tls=True, 
                           tlsAllowInvalidCertificates=True,
                           serverSelectionTimeoutMS=60000)
        client.admin.command('ping')
        print("✅ Connection successful!")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
    
    print("\n" + "=" * 50)
    print("❌ All connection attempts failed!")
    print("\nPossible issues:")
    print("1. Username/password incorrect")
    print("2. User doesn't exist in MongoDB Atlas")
    print("3. User doesn't have proper permissions")
    print("4. IP address not whitelisted")
    print("5. Cluster is not accessible")
    
    return False

def create_mongodb_user_instructions():
    """Print instructions for creating MongoDB user"""
    print("\n" + "=" * 50)
    print("📋 How to create a MongoDB Atlas user:")
    print("=" * 50)
    print("1. Go to: https://cloud.mongodb.com")
    print("2. Sign in to your account")
    print("3. Select your cluster (cluster0)")
    print("4. Click 'Database Access' in the left sidebar")
    print("5. Click 'Add New Database User'")
    print("6. Choose 'Password' authentication")
    print("7. Enter:")
    print("   - Username: varshini")
    print("   - Password: varshini123")
    print("8. Set Database User Privileges to 'Read and write to any database'")
    print("9. Click 'Add User'")
    print("\n10. Go to 'Network Access'")
    print("11. Click 'Add IP Address'")
    print("12. Choose 'Allow Access from Anywhere' (0.0.0.0/0)")
    print("13. Click 'Confirm'")

if __name__ == "__main__":
    success = test_mongodb_connection()
    
    if not success:
        create_mongodb_user_instructions()
        
        print("\n" + "=" * 50)
        print("🔄 Alternative: Use SQLite for now")
        print("=" * 50)
        print("Your app is already configured to use SQLite when MongoDB fails.")
        print("You can run your app with: python app.py")
        print("It will work with the local SQLite database.")

