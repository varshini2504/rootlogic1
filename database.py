from pymongo import MongoClient
import certifi
import ssl
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from config import MONGODB_URI, MONGODB_DATABASE, MONGODB_TLS, MONGODB_TLS_ALLOW_INVALID_CERTS
import sys

class Database:
    def __init__(self):
        client_kwargs = {
            'serverSelectionTimeoutMS': 30000,
        }
        
        # Apply TLS options when connecting to MongoDB Atlas or when explicitly enabled
        if MONGODB_TLS:
            # Use PyMongo v4-supported TLS options only
            client_kwargs.update({
                'tls': True,
                'tlsAllowInvalidCertificates': MONGODB_TLS_ALLOW_INVALID_CERTS,
            })
            
            # Handle SSL issues on Windows with compatible options
            if sys.platform.startswith('win'):
                # Windows-specific SSL configuration - use only compatible options
                if MONGODB_TLS_ALLOW_INVALID_CERTS:
                    # When allowing invalid certs, we can be more lenient
                    pass  # Keep the basic tlsAllowInvalidCertificates setting
            
            if not MONGODB_TLS_ALLOW_INVALID_CERTS:
                try:
                    client_kwargs['tlsCAFile'] = certifi.where()
                except Exception as e:
                    print(f"Warning: Could not load certifi CA bundle: {e}")
                    # Fallback to system CA store
                    pass
                # If not using certifi, rely on OS trust store (no tlsCAFile)
        
        try:
            self.client = MongoClient(MONGODB_URI, **client_kwargs)
            # Test the connection
            self.client.admin.command('ping')
            print("✓ MongoDB connection successful!")
        except Exception as e:
            print(f"✗ MongoDB connection failed: {e}")
            print("Trying alternative connection method...")
            
            # Fallback connection with minimal SSL requirements
            fallback_kwargs = {
                'serverSelectionTimeoutMS': 10000,
                'tls': True,
                'tlsAllowInvalidCertificates': True,
            }
            
            try:
                self.client = MongoClient(MONGODB_URI, **fallback_kwargs)
                self.client.admin.command('ping')
                print("✓ MongoDB connection successful with fallback settings!")
            except Exception as fallback_error:
                print(f"✗ Fallback connection also failed: {fallback_error}")
                print("Please check your MongoDB Atlas connection string and network settings.")
                raise fallback_error
        
        self.db = self.client[MONGODB_DATABASE]
        self.users = self.db.users
        self.predictions = self.db.predictions
        
        # Create indexes for better performance
        try:
            self.users.create_index("email", unique=True)
            self.predictions.create_index("user_id")
            self.predictions.create_index("date")
            print("✓ Database indexes created successfully!")
        except Exception as e:
            print(f"Warning: Could not create indexes: {e}")
    
    def create_user(self, fullname, email, password):
        """Create a new user in MongoDB"""
        try:
            hashed_password = generate_password_hash(password)
            user_data = {
                "fullname": fullname,
                "email": email,
                "password": hashed_password,
                "created_at": datetime.utcnow()
            }
            result = self.users.insert_one(user_data)
            return result.inserted_id
        except Exception as e:
            raise e
    
    def get_user_by_email(self, email):
        """Get user by email"""
        return self.users.find_one({"email": email})
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        from bson import ObjectId
        return self.users.find_one({"_id": ObjectId(user_id)})
    
    def verify_user(self, email, password):
        """Verify user credentials"""
        user = self.get_user_by_email(email)
        if user and check_password_hash(user['password'], password):
            return user
        return None
    
    def save_prediction(self, user_id, crop):
        """Save a new prediction"""
        from bson import ObjectId
        prediction_data = {
            "user_id": ObjectId(user_id),
            "crop": crop,
            "date": datetime.utcnow()
        }
        result = self.predictions.insert_one(prediction_data)
        return result.inserted_id
    
    def get_user_predictions(self, user_id, limit=5):
        """Get recent predictions for a user"""
        from bson import ObjectId
        predictions = self.predictions.find(
            {"user_id": ObjectId(user_id)}
        ).sort("date", -1).limit(limit)
        
        # Convert ObjectId to string for JSON serialization
        result = []
        for pred in predictions:
            pred['_id'] = str(pred['_id'])
            pred['user_id'] = str(pred['user_id'])
            pred['date'] = pred['date'].strftime('%Y-%m-%d %H:%M')
            result.append(pred)
        
        return result
    
    def close(self):
        """Close database connection"""
        self.client.close()

# Global database instance
db = Database() 