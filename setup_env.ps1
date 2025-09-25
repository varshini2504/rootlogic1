# PowerShell script to set MongoDB environment variables
# Run this script before starting your Flask app

Write-Host "Setting up MongoDB Atlas environment variables..." -ForegroundColor Green

# Set MongoDB connection string with actual password
$env:MONGODB_URI = "mongodb+srv://varshini:varshini123@cluster0.limwip7.mongodb.net/rootlogic?retryWrites=true&w=majority"

# Set other MongoDB options
$env:MONGODB_TLS = "true"
$env:MONGODB_TLS_ALLOW_INVALID_CERTS = "true"

Write-Host "Environment variables set successfully!" -ForegroundColor Green
Write-Host "MONGODB_URI: $env:MONGODB_URI" -ForegroundColor Yellow
Write-Host "MONGODB_TLS: $env:MONGODB_TLS" -ForegroundColor Yellow
Write-Host "MONGODB_TLS_ALLOW_INVALID_CERTS: $env:MONGODB_TLS_ALLOW_INVALID_CERTS" -ForegroundColor Yellow

Write-Host "`nNow you can run: python app.py" -ForegroundColor Cyan
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
