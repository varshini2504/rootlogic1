@echo off
echo Setting up MongoDB Atlas environment variables...
echo.

REM Set MongoDB connection string with actual password
set MONGODB_URI=mongodb+srv://varshini:varshini123@cluster0.limwip7.mongodb.net/

REM Set other MongoDB options
set MONGODB_TLS=true
set MONGODB_TLS_ALLOW_INVALID_CERTS=true

echo Environment variables set successfully!
echo MONGODB_URI: %MONGODB_URI%
echo MONGODB_TLS: %MONGODB_TLS%
echo MONGODB_TLS_ALLOW_INVALID_CERTS: %MONGODB_TLS_ALLOW_INVALID_CERTS%
echo.
echo Now you can run: python app.py
echo.
pause
