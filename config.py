import os
import sys
from dotenv import load_dotenv

load_dotenv()

# MongoDB Configuration
MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb+srv://varshini:varshini123@cluster0.limwip7.mongodb.net/rootlogic?retryWrites=true&w=majority')
MONGODB_DATABASE = os.environ.get('MONGODB_DATABASE', 'rootlogic')

# MongoDB SSL/TLS Configuration
MONGODB_TLS = os.environ.get('MONGODB_TLS', 'true')
MONGODB_TLS_ALLOW_INVALID_CERTS = os.environ.get('MONGODB_TLS_ALLOW_INVALID_CERTS', 'true' if sys.platform == 'win32' else 'false')

# Flask Configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'your_secret_key_here_change_this')
FLASK_ENV = os.environ.get('FLASK_ENV', 'development') 