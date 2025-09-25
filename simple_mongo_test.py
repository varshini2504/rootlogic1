#!/usr/bin/env python3
"""
Simple MongoDB Atlas Connection Test
Replace the connection string with your actual credentials
"""

import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, OperationFailure

def test_mongodb_connection():
    print("🔍 Testing MongoDB Atlas Connection...")
    print("=" * 50)
    
    # REPLACE THIS WITH YOUR ACTUAL CONNECTION STRING
    # Format: mongodb+srv://username:password@cluster.mongodb.net/
    connection_string = "mongodb+srv://varshini:varshini123@cluster0.limwip7.mongodb.net/"
    
    print(f"🔗 Connection string: {connection_string}")
    print("⚠️  Make sure to replace 'varshini123' with your actual password if different!")
    print()
    
    try:
        # Create client
        print("🔧 Creating MongoDB client...")
        client = MongoClient(connection_string, 
                           serverSelectionTimeoutMS=10000,
                           connectTimeoutMS=10000)
        
        # Test connection
        print("🔍 Testing connection...")
        client.admin.command('ping')
        print("✅ Connection successful! MongoDB Atlas is working.")
        
        # Get database info
        db = client.get_database()
        print(f"📊 Connected to database: {db.name}")
        
        # List collections
        collections = db.list_collection_names()
        print(f"📁 Collections: {collections}")
        
        client.close()
        return True
        
    except OperationFailure as e:
        print(f"❌ Authentication failed: {e}")
        print("🔑 This usually means:")
        print("   - Username is incorrect")
        print("   - Password is incorrect")
        print("   - User doesn't have access to this database")
        return False
        
    except ServerSelectionTimeoutError as e:
        print(f"❌ Connection timeout: {e}")
        print("🌐 This usually means:")
        print("   - Network issues")
        print("   - Firewall blocking connection")
        print("   - MongoDB Atlas cluster is down")
        return False
        
    except ConnectionFailure as e:
        print(f"❌ Connection failed: {e}")
        print("🔌 This usually means:")
        print("   - Invalid connection string")
        print("   - Network connectivity issues")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 MongoDB Atlas Connection Test")
    print("=" * 50)
    print()
    print("📝 INSTRUCTIONS:")
    print("1. If your password is not 'varshini123', edit this file and replace it")
    print("2. Make sure your username is correct (currently set to 'varshini')")
    print("3. Run this script to test the connection")
    print()
    
    # Test the connection directly since password is already set
    success = test_mongodb_connection()
    
    if success:
        print("\n🎉 MongoDB Atlas connection test passed!")
        print("   You can now run your main app: python app.py")
    else:
        print("\n💡 Troubleshooting tips:")
        print("   1. Double-check your username and password")
        print("   2. Make sure your IP is whitelisted in MongoDB Atlas")
        print("   3. Check if your cluster is running")
        print("   4. Verify the connection string format")
