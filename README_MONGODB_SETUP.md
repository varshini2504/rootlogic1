# MongoDB Atlas Setup for RootLogic

This guide will help you connect your RootLogic application to MongoDB Atlas.

## Prerequisites

1. Install the new dependencies:
```bash
pip install -r requirements.txt
```

## MongoDB Atlas Setup

### 1. Create MongoDB Atlas Account
1. Go to [MongoDB Atlas](https://www.mongodb.com/atlas)
2. Sign up for a free account
3. Create a new cluster (M0 Free tier is sufficient)

### 2. Get Your Connection String
1. In your MongoDB Atlas dashboard, click "Connect"
2. Choose "Connect your application"
3. Copy the connection string
4. Replace `<username>`, `<password>`, and `<dbname>` with your actual values

### 3. Environment Variables Setup

Create a `.env` file in your project root with the following content:

```env
# MongoDB Atlas Connection String
MONGODB_URI=mongodb+srv://your_username:your_password@your_cluster.mongodb.net/rootlogic?retryWrites=true&w=majority

# Database Name
DATABASE_NAME=rootlogic

# Flask Secret Key (Change this to a secure random string)
SECRET_KEY=your_very_secret_key_here_change_this
```

### 4. Security Setup

1. In MongoDB Atlas, go to "Network Access"
2. Add your IP address or use "0.0.0.0/0" for development (not recommended for production)
3. Go to "Database Access" and create a database user with read/write permissions

## Database Structure

The application will automatically create the following collections:

### Users Collection
```json
{
  "_id": "ObjectId",
  "fullname": "string",
  "email": "string (unique)",
  "password": "hashed_string",
  "created_at": "datetime"
}
```

### Predictions Collection
```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId (reference to users)",
  "crop": "string",
  "date": "datetime"
}
```

## Running the Application

1. Make sure your `.env` file is properly configured
2. Run the application:
```bash
python app.py
```

### Windows/PowerShell quick env setup

```powershell
$env:MONGODB_URI='your_connection_string_here'
$env:DATABASE_NAME='rootlogic'
$env:SECRET_KEY='change_me'
# TLS options (enabled by default). For debugging only, you may allow invalid certs:
$env:MONGODB_TLS='true'
# Use only temporarily if you see TLS handshake errors; prefer fixing certs/network.
$env:MONGODB_TLS_ALLOW_INVALID_CERTS='true'
```

The app uses `certifi` for the CA bundle and enables TLS automatically when `MONGODB_TLS` is true.
If you are behind a corporate proxy or antivirus doing TLS interception, you may need to add an
exception for `*.mongodb.net` or temporarily set `MONGODB_TLS_ALLOW_INVALID_CERTS='true'` to verify connectivity.

## Migration from SQLite

If you have existing data in SQLite, you can migrate it using the following script:

```python
# migration_script.py
import sqlite3
from database import db
from datetime import datetime

def migrate_from_sqlite():
    # Connect to SQLite
    sqlite_conn = sqlite3.connect('database.db')
    sqlite_conn.row_factory = sqlite3.Row
    
    # Get users
    users = sqlite_conn.execute('SELECT * FROM users').fetchall()
    for user in users:
        try:
            db.create_user(user['fullname'], user['email'], user['password'])
            print(f"Migrated user: {user['email']}")
        except Exception as e:
            print(f"Error migrating user {user['email']}: {e}")
    
    # Get predictions
    predictions = sqlite_conn.execute('SELECT * FROM predictions').fetchall()
    for pred in predictions:
        try:
            db.save_prediction(str(pred['user_id']), pred['crop'])
            print(f"Migrated prediction: {pred['crop']}")
        except Exception as e:
            print(f"Error migrating prediction: {e}")
    
    sqlite_conn.close()

if __name__ == "__main__":
    migrate_from_sqlite()
```

## Troubleshooting

### Connection Issues
- Verify your MongoDB Atlas connection string
- Check if your IP is whitelisted in Network Access
- Ensure your database user has proper permissions

### Authentication Issues
- Make sure your database username and password are correct
- Check if your database user has the right roles assigned

### Performance Issues
- The application automatically creates indexes for better performance
- Monitor your MongoDB Atlas usage in the dashboard

## Security Notes

1. Never commit your `.env` file to version control
2. Use strong, unique passwords for your database users
3. In production, use environment variables instead of `.env` file
4. Regularly rotate your database passwords
5. Use MongoDB Atlas's built-in security features like VPC peering for production

## Support

If you encounter any issues:
1. Check the MongoDB Atlas logs in your dashboard
2. Verify your connection string format
3. Test your connection using MongoDB Compass
4. Check the Flask application logs for detailed error messages 