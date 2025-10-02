from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response
import pandas as pd
import joblib
import numpy as np
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
import os
from datetime import datetime
from config import SECRET_KEY, MONGODB_URI, MONGODB_DATABASE
import sqlite3
from bson.objectid import ObjectId
from database import db

app = Flask(__name__)
app.secret_key = SECRET_KEY

# --- Model Loading ---
model = joblib.load('crop_recommendation_model.pkl')
scaler = joblib.load('scaler.pkl')

# --- MongoDB Database Setup ---
def init_mongodb():
    """Initialize MongoDB connection with proper error handling"""
    try:
        client_kwargs = {
            'serverSelectionTimeoutMS': 30000,
            'tls': True,
            'tlsAllowInvalidCertificates': True,
        }
        
        mongodb_uri = MONGODB_URI
        database_name = MONGODB_DATABASE
        
        print(f"🔗 Connecting to MongoDB: {mongodb_uri[:30]}...")
        
        client = MongoClient(mongodb_uri, **client_kwargs)
        
        client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        
        db = client[database_name]
        
        users_collection = db.users
        predictions_collection = db.predictions
        
        users_collection.create_index("email", unique=True)
        predictions_collection.create_index("user_id")
        predictions_collection.create_index("date")
        
        print("✅ MongoDB collections and indexes created successfully!")
        
        return client, db
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        print("🔄 Falling back to local SQLite database...")
        return None, None

mongodb_client, mongodb_db = init_mongodb()

# --- SQLite Fallback Setup ---
def init_sqlite_fallback():
    """Initialize SQLite database as fallback if MongoDB fails"""
    try:
        conn = sqlite3.connect('database.db', timeout=20.0, check_same_thread=False)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fullname TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                crop TEXT NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ SQLite fallback database initialized!")
    except Exception as e:
        print(f"❌ SQLite fallback initialization error: {e}")

if mongodb_db is None:
    init_sqlite_fallback()

# --- Database Functions ---
def create_user(fullname, email, password):
    """Create a new user in MongoDB or SQLite"""
    if mongodb_db is not None:
        try:
            # Use the MongoDB database class
            user_id = db.create_user(fullname, email, password)
            return str(user_id)
        except Exception as e:
            if "duplicate" in str(e).lower() or "already exists" in str(e).lower():
                raise Exception("Email already exists")
            else:
                raise e
    else:
        return create_user_sqlite(fullname, email, password)

def get_user_by_email(email):
    """Get user by email from MongoDB or SQLite"""
    if mongodb_db is not None:
        # Use the MongoDB database class
        user = db.get_user_by_email(email)
        if user:
            user['id'] = str(user['_id'])
            return user
        return None
    else:
        return get_user_by_email_sqlite(email)

def get_user_by_id(user_id):
    """Get user by ID from MongoDB or SQLite"""
    if mongodb_db is not None:
        try:
            # Use the MongoDB database class
            user = db.get_user_by_id(user_id)
            if user:
                user['id'] = str(user['_id'])
                return user
            return None
        except Exception:
            return None
    else:
        # Assuming SQLite ID is integer
        return get_user_by_id_sqlite(user_id)

def verify_user(email, password):
    """Verify user credentials from MongoDB or SQLite"""
    if mongodb_db is not None:
        # Use the MongoDB database class and normalize id field
        user = db.verify_user(email, password)
        if user:
            try:
                user['id'] = str(user['_id'])
            except Exception:
                pass
            return user
        return None
    else:
        user = get_user_by_email(email)
        if user and check_password_hash(user['password'], password):
            return user
        return None

def save_prediction(user_id, crop):
    """Save prediction to MongoDB or SQLite"""
    if mongodb_db is not None:
        # Use the MongoDB database class
        db.save_prediction(user_id, crop)
    else:
        save_prediction_sqlite(user_id, crop)

def get_user_predictions(user_id, limit=5):
    """Get user predictions from MongoDB or SQLite"""
    if mongodb_db is not None:
        # Use the MongoDB database class
        return db.get_user_predictions(user_id, limit)
    else:
        return get_user_predictions_sqlite(user_id, limit)

# --- Translations Dictionary ---
translations = {
    'en': {
        'title': 'RootLogic', 'get_started': 'Get Started', 'login': 'Login', 'signup': 'Sign Up',
        'logout': 'Logout', 'dashboard': 'Dashboard', 'home': 'Home', 'about': 'About',
        'new_prediction': 'New Prediction', 'about_us': 'About Us',
        'about_project': 'RootLogic is a project dedicated to revolutionizing agriculture through technology. Our goal is to empower farmers with data-driven insights to make informed decisions, improve crop yield, and promote sustainable farming practices.',
        'proceed_to_analysis': 'Proceed to Analysis', 'prediction_page': 'Crop Prediction',
        'nitrogen': 'Nitrogen (N)', 'phosphorus': 'Phosphorus (P)', 'potassium': 'Potassium (K)',
        'temperature': 'Temperature (°C)', 'humidity': 'Humidity (%)', 'ph': 'pH Value',
        'rainfall': 'Rainfall (mm)', 'predict': 'Predict', 'recommended_crop': 'Recommended Crop',
        'nutrient_deficiency': 'Nutrient Deficiency Detected', 'no_deficiency': 'No significant nutrient deficiency detected.',
        'fertilizer_tips': 'Get Fertilizer Tips', 'suggestions_page': 'Fertilizer Suggestions',
        'nitrogen_deficiency_tips': 'For Nitrogen deficiency, consider using urea, ammonium nitrate, or organic compost.',
        'phosphorus_deficiency_tips': 'For Phosphorus deficiency, apply superphosphate, bone meal, or rock phosphate.',
        'potassium_deficiency_tips': 'For Potassium deficiency, use muriate of potash, sulfate of potash, or wood ash.',
        'welcome_back': 'Welcome Back!', 'email_address': 'Email Address', 'password': 'Password',
        'dont_have_account': "Don't have an account?", 'create_your_account': 'Create Your Account',
        'full_name': 'Full Name', 'confirm_password': 'Confirm Password', 'already_have_account': 'Already have an account?',
        'welcome_user': 'Welcome,', 'manage_predictions': 'Manage your crop predictions and analysis here.',
        'recent_predictions': 'Recent Predictions', 'no_predictions_yet': 'No predictions yet.',
        'quick_actions': 'Quick Actions', 'view_suggestions': 'View Suggestions', 'back_to_prediction': 'Back to Prediction',
        'predict_again': 'Predict Again', 'password_min_length': 'Password must be at least 6 characters long.',
        'passwords_no_match': 'Passwords do not match.', 'email_exists': 'An account with this email already exists.',
        'login_to_access': 'Please log in to access this page.', 'invalid_credentials': 'Invalid email or password. Please try again.',
        'logged_in_successfully': 'Successfully logged in!', 'logged_out_successfully': 'You have been successfully logged out.',
        'account_created_successfully': 'Account created successfully! Please log in.'
    },
    'ta': {
        'title': 'ரூட்லாஜிக்', 'get_started': 'தொடங்கவும்', 'login': 'உள்நுழைய', 'signup': 'பதிவு செய்யவும்',
        'logout': 'வெளியேறு', 'dashboard': ' டாஷ்போர்டு', 'home': 'முகப்பு', 'about': 'பற்றி',
        'new_prediction': 'புதிய கணிப்பு', 'about_us': 'எங்களைப் பற்றி',
        'about_project': 'ரூட்லாஜிக் என்பது திட்டமாகும். விவசாயிகளுக்கு தரவு சார்ந்த நுண்ணறிவுகளை வழங்குவதே எங்கள் குறிக்கோள், தகவலறிந்த முடிவுகளை எடுக்கவும், பயிர் விளைச்சலை மேம்படுத்தவும், நிலையான விவசாய நடைமுறைகளை ஊக்குவிக்கவும்.',
        'proceed_to_analysis': 'பகுப்பாய்விற்கு தொடரவும்', 'prediction_page': 'பயிர் கணிப்பு',
        'nitrogen': 'நைட்ரஜன் (N)', 'phosphorus': 'பாஸ்பரஸ் (P)', 'potassium': 'பொட்டாசியம் (K)',
        'temperature': 'வெப்பநிலை (°C)', 'humidity': 'ஈரப்பதம் (%)', 'ph': 'pH மதிப்பு',
        'rainfall': 'மழைப்பொழிவு (மிமீ)', 'predict': 'கணிக்கவும்', 'recommended_crop': 'பரிந்துரைக்கப்பட்ட பயிர்',
        'nutrient_deficiency': 'ஊட்டச்சத்து குறைபாடு கண்டறியப்பட்டது', 'no_deficiency': 'குறிப்பிடத்தக்க ஊட்டச்சத்து குறைபாடு எதுவும் கண்டறியப்படவில்லை.',
        'fertilizer_tips': 'உர ஆலோசனைகளைப் பெறுங்கள்', 'suggestions_page': 'உர ஆலோசனைகள்',
        'nitrogen_deficiency_tips': 'நைட்ரஜன் குறைபாட்டிற்கு, யூரியா, அம்மோனியம் நைட்ரேட் அல்லது கரிம உரத்தைப் பயன்படுத்தவும்.',
        'phosphorus_deficiency_tips': 'பாஸ்பரஸ் குறைபாட்டிற்கு, சூப்பர் பாஸ்பேட், எலும்பு உணவு அல்லது ராக் பாஸ்பேட் பயன்படுத்தவும்.',
        'potassium_deficiency_tips': 'பொட்டாசியம் குறைபாட்டிற்கு, பொட்டாஷ், சல்பேட் ஆஃப் பொட்டாஷ் அல்லது மர சாம்பலைப் பயன்படுத்தவும்.',
        'welcome_back': 'மீண்டும் வருக!', 'email_address': 'மின்னஞ்சல் முகவரி', 'password': 'கடவுச்சொல்',
        'dont_have_account': 'கணக்கு இல்லையா?', 'create_your_account': 'உங்கள் கணக்கை உருவாக்கவும்',
        'full_name': 'முழு பெயர்', 'confirm_password': 'கடவுச்சொல்லை உறுதிப்படுத்தவும்', 'already_have_account': 'ஏற்கனவே கணக்கு உள்ளதா?',
        'welcome_user': 'வருக,', 'manage_predictions': 'உங்கள் பயிர் கணிப்புகள் மற்றும் பகுப்பாய்வை இங்கே நிர்வகிக்கவும்.',
        'recent_predictions': 'சமீபத்திய கணிப்புகள்', 'no_predictions_yet': 'இன்னும் கணிப்புகள் இல்லை.',
        'quick_actions': 'விரைவு நடவடிக்கைகள்', 'view_suggestions': 'பரிந்துரைகளைக் காண்க', 'back_to_prediction': 'கணிப்புக்குத் திரும்பு',
        'predict_again': 'மீண்டும் கணிக்கவும்', 'password_min_length': 'கடவுச்சொல் குறைந்தது 6 எழுத்துகள் நீளமாக இருக்க வேண்டும்.',
        'passwords_no_match': 'கடவுச்சொற்கள் பொருந்தவில்லை.', 'email_exists': 'இந்த மின்னஞ்சலில் ஏற்கனவே ஒரு கணக்கு உள்ளது.',
        'login_to_access': 'இந்த பக்கத்தை அணுக దయచేసి లాగిన్ అవ్వండి.', 'invalid_credentials': 'தவறான மின்னஞ்சல் அல்லது கடவுச்சொல். மீண்டும் முயல்க.',
        'logged_in_successfully': 'வெற்றிகரமாக உள்நுழைந்துவிட்டீர்கள்!', 'logged_out_successfully': 'நீங்கள் வெற்றிகரமாக வெளியேறிவிட்டீர்கள்.',
        'account_created_successfully': 'கணக்கு வெற்றிகரமாக உருவாக்கப்பட்டது! దయచేసి లాగిన్ అవ్వండి.'
    }
}

# --- Decorators & Helpers ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        lang = kwargs.get('lang', 'en')
        if 'user_id' not in session:
            flash(translations[lang]['login_to_access'], 'error')
            return redirect(url_for('login', lang=lang))
        return f(*args, **kwargs)
    return decorated_function

def get_locale(lang_code):
    return translations.get(lang_code, translations['en'])

# --- Routes ---
@app.route('/')
def root():
    lang = request.cookies.get('lang', 'en')
    return redirect(url_for('index', lang=lang))

@app.route('/<lang>')
def index(lang):
    t = get_locale(lang)
    resp = make_response(render_template('index.html', lang=lang, t=t))
    resp.set_cookie('lang', lang)
    return resp

@app.route('/<lang>/about')
def about(lang):
    t = get_locale(lang)
    resp = make_response(render_template('about.html', lang=lang, t=t))
    resp.set_cookie('lang', lang)
    return resp

@app.route('/<lang>/login', methods=['GET', 'POST'])
def login(lang):
    t = get_locale(lang)
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = verify_user(email, password)
        if user:
            session['user_id'] = user['id']
            flash(t['logged_in_successfully'], 'success')
            return redirect(url_for('dashboard', lang=lang))
        else:
            flash(t['invalid_credentials'], 'error')
    return render_template('login.html', lang=lang, t=t)

@app.route('/<lang>/signup', methods=['GET', 'POST'])
def signup(lang):
    t = get_locale(lang)
    if request.method == 'POST':
        fullname = request.form['fullname']
        email = request.form['email']
        password = request.form['password']
        if len(password) < 6:
            flash(t['password_min_length'], 'error')
        elif password != request.form['confirm_password']:
            flash(t['passwords_no_match'], 'error')
        else:
            try:
                create_user(fullname, email, password)
                flash(t['account_created_successfully'], 'success')
                return redirect(url_for('login', lang=lang))
            except Exception as e:
                flash(t['email_exists'], 'error')
    return render_template('signup.html', lang=lang, t=t)

@app.route('/<lang>/logout')
def logout(lang):
    session.clear()
    flash(translations[lang]['logged_out_successfully'], 'success')
    return redirect(url_for('index', lang=lang))

@app.route('/<lang>/dashboard')
@login_required
def dashboard(lang):
    t = get_locale(lang)
    user = get_user_by_id(session['user_id'])
    if not user:
        flash('User not found. Please log in again.', 'error')
        return redirect(url_for('logout', lang=lang))
    predictions = get_user_predictions(session['user_id'])
    return render_template('dashboard.html', lang=lang, t=t, user=user, predictions=predictions)

@app.route('/<lang>/prediction', methods=['GET', 'POST'])
@login_required
def prediction(lang):
    t = get_locale(lang)
    if request.method == 'POST':
        try:
            features = [
                float(request.form['nitrogen']), float(request.form['phosphorus']),
                float(request.form['potassium']), float(request.form['temperature']),
                float(request.form['humidity']), float(request.form['ph']),
                float(request.form['rainfall'])
            ]
            input_data = np.array([features])
            input_scaled = scaler.transform(input_data)
            prediction_result = model.predict(input_scaled)[0]
            
            save_prediction(session['user_id'], prediction_result)
            
            deficiency = []
            if features[0] < 50: deficiency.append('nitrogen')
            if features[1] < 50: deficiency.append('phosphorus')
            if features[2] < 50: deficiency.append('potassium')
            
            return render_template('result.html', lang=lang, t=t, crop=prediction_result, deficiency=deficiency)
        except ValueError:
            flash('Please enter valid numeric values for all fields.', 'error')
    return render_template('prediction.html', lang=lang, t=t)

@app.route('/<lang>/suggestions')
@login_required
def suggestions(lang):
    t = get_locale(lang)
    deficiency_name = request.args.get('deficiency', 'none')
    return render_template('suggestions.html', lang=lang, t=t, deficiency=deficiency_name)

# --- SQLite Fallback Functions ---
def create_user_sqlite(fullname, email, password):
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        hashed_password = generate_password_hash(password)
        cursor.execute('INSERT INTO users (fullname, email, password) VALUES (?, ?, ?)',
                       (fullname, email, hashed_password))
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        raise Exception("Email already exists")

def get_user_by_email_sqlite(email):
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def get_user_by_id_sqlite(user_id):
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def save_prediction_sqlite(user_id, crop):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO predictions (user_id, crop) VALUES (?, ?)', (user_id, crop))
    conn.commit()
    conn.close()

def get_user_predictions_sqlite(user_id, limit=5):
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT crop, date FROM predictions WHERE user_id = ? ORDER BY date DESC LIMIT ?', (user_id, limit))
    predictions = cursor.fetchall()
    conn.close()
    return [{'crop': p['crop'], 'date': p['date']} for p in predictions]

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)