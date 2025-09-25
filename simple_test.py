#!/usr/bin/env python3
"""
Simple MongoDB Atlas connection test with fixed SSL configuration
"""

import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_mongodb_connection():
    """Test MongoDB Atlas connection with compatible SSL options"""
    print("Testing MongoDB Atlas connection...")
    
    # Get connection string from environment
    mongodb_uri = os.getenv('MONGODB_URI')
    if not mongodb_uri:
        print("❌ MONGODB_URI not found in environment variables")
        print("Please run setup_env.ps1 or set the environment variable manually")
        return False
    
    print(f"Connection string: {mongodb_uri[:50]}...")
    
    try:
        # Use only compatible SSL options
        client_kwargs = {
            'tls': True,
            'tlsAllowInvalidCertificates': True,
            'serverSelectionTimeoutMS': 10000,
        }
        
        # Create client
        client = MongoClient(mongodb_uri, **client_kwargs)
        
        # Test connection
        client.admin.command('ping')
        print("✅ MongoDB Atlas connection successful!")
        
        # Test database access
        db = client[os.getenv('DATABASE_NAME', 'rootlogic')]
        collections = db.list_collection_names()
        print(f"✅ Database access successful! Collections: {collections}")
        
        client.close()
        return True
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 50)
    print("RootLogic MongoDB Atlas Connection Test")
    print("=" * 50)
    
    # Check environment variables
    print("\nEnvironment Variables:")
    env_vars = ['MONGODB_URI', 'DATABASE_NAME', 'MONGODB_TLS', 'MONGODB_TLS_ALLOW_INVALID_CERTS']
    for var in env_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive information
            if 'URI' in var and 'mongodb' in value:
                display_value = value[:30] + "..." if len(value) > 30 else value
            else:
                display_value = value
            print(f"  {var}: {display_value}")
        else:
            print(f"  {var}: ❌ Not set")
    
    print("\n" + "=" * 50)
    
    # Test connection
    if test_mongodb_connection():
        print("\n🎉 All tests passed! Your MongoDB Atlas setup is working correctly.")
        print("You can now run your Flask application with: python app.py")
    else:
        print("\n⚠️  Connection test failed. Please check your configuration.")
        print("Refer to TROUBLESHOOTING.md for help.")

if __name__ == "__main__":
    main()
