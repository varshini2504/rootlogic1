# MongoDB Atlas Connection Troubleshooting Guide

## Common SSL/TLS Issues on Windows

### 1. SSL Handshake Failures
**Error**: `SSL handshake failed: [SSL: TLSV1_ALERT_INTERNAL_ERROR] tlsv1 alert internal error`

**Solutions**:
- **Option A**: Use the provided setup scripts
  ```powershell
  # In PowerShell
  .\setup_env.ps1
  ```
  
- **Option B**: Set environment variables manually
  ```powershell
  $env:MONGODB_TLS_ALLOW_INVALID_CERTS='true'
  $env:MONGODB_TLS='true'
  $env:MONGODB_URI='your_connection_string_here'
  ```

### 2. Certificate Authority Issues
**Error**: `SSL handshake failed: certificate verify failed`

**Solutions**:
- Update your Python packages: `pip install --upgrade certifi pymongo`
- Check if you're behind a corporate proxy or firewall
- Temporarily allow invalid certificates (for testing only)

### 3. Network/Firewall Issues
**Error**: `ServerSelectionTimeoutError: Timeout: 30.0s`

**Solutions**:
- Check if your IP is whitelisted in MongoDB Atlas Network Access
- Try using `0.0.0.0/0` temporarily (not recommended for production)
- Check Windows Firewall settings
- Disable antivirus temporarily to test

## Step-by-Step Resolution

### Step 1: Get Your MongoDB Atlas Connection String
1. Go to [MongoDB Atlas](https://cloud.mongodb.com)
2. Sign in to your account
3. Select your cluster
4. Click "Connect"
5. Choose "Connect your application"
6. Copy the connection string

### Step 2: Set Up Environment Variables
**Using PowerShell (Recommended)**:
```powershell
# Edit setup_env.ps1 and replace the MONGODB_URI
# Then run:
.\setup_env.ps1
```

**Using Command Prompt**:
```cmd
# Edit setup_env.bat and replace the MONGODB_URI
# Then run:
setup_env.bat
```

**Manual Setup**:
```powershell
$env:MONGODB_URI='mongodb+srv://username:password@cluster.mongodb.net/rootlogic?retryWrites=true&w=majority'
$env:DATABASE_NAME='rootlogic'
$env:SECRET_KEY='your_secret_key'
$env:MONGODB_TLS='true'
$env:MONGODB_TLS_ALLOW_INVALID_CERTS='true'
```

### Step 3: Test Connection
```bash
python test_connection.py
```

### Step 4: Run Application
```bash
python app.py
```

## Alternative Solutions

### Solution 1: Use SQLite Instead (Temporary)
If MongoDB Atlas continues to have issues, you can temporarily use SQLite:

1. Comment out the MongoDB import in `app.py`
2. Uncomment the SQLite database code
3. The application will work with local SQLite database

### Solution 2: MongoDB Local Installation
Install MongoDB Community Edition locally:
1. Download from [MongoDB Download Center](https://www.mongodb.com/try/download/community)
2. Install and start MongoDB service
3. Use connection string: `mongodb://localhost:27017/rootlogic`

### Solution 3: Different MongoDB Atlas Cluster
1. Create a new cluster in a different region
2. Try different connection options
3. Check if the issue is region-specific

## Environment-Specific Issues

### Windows 10/11
- **Antivirus Interference**: Temporarily disable antivirus
- **Windows Defender**: Add MongoDB to exclusions
- **Corporate Network**: Check proxy settings

### Python Version Issues
- **Python 3.13**: Known SSL issues, try Python 3.11 or 3.12
- **Virtual Environment**: Ensure you're using the correct Python version

### Package Version Issues
```bash
pip install --upgrade pymongo certifi requests
```

## Verification Steps

### 1. Check Environment Variables
```powershell
Get-ChildItem Env: | Where-Object {$_.Name -like "*MONGODB*"}
```

### 2. Test Basic Connection
```python
from pymongo import MongoClient
import os

uri = os.getenv('MONGODB_URI')
client = MongoClient(uri, tlsAllowInvalidCertificates=True)
client.admin.command('ping')
print("Connection successful!")
```

### 3. Check Network Connectivity
```bash
ping your-cluster.mongodb.net
telnet your-cluster.mongodb.net 27017
```

## Still Having Issues?

1. **Check MongoDB Atlas Status**: [Status Page](https://status.mongodb.com/)
2. **Review Logs**: Check MongoDB Atlas logs in dashboard
3. **Contact Support**: MongoDB Atlas support for connection issues
4. **Community Help**: [MongoDB Community Forums](https://www.mongodb.com/community/forums/)

## Security Notes

⚠️ **Important**: The `MONGODB_TLS_ALLOW_INVALID_CERTS=true` setting is for testing only. In production:
- Use proper SSL certificates
- Set `MONGODB_TLS_ALLOW_INVALID_CERTS=false`
- Use strong authentication
- Whitelist specific IP addresses only
