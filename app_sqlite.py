from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response
import pandas as pd
import joblib
import numpy as np
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_very_secret_key_here_change_this'

# --- Model Loading (Unchanged) ---
model = joblib.load('crop_recommendation_model.pkl')
scaler = joblib.load('scaler.pkl')

# --- SQLite Database Setup ---
def init_db():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create predictions table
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

# Initialize database
init_db()

# --- Database Functions ---
def create_user(fullname, email, password):
    """Create a new user in SQLite"""
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        hashed_password = generate_password_hash(password)
        cursor.execute(
            'INSERT INTO users (fullname, email, password) VALUES (?, ?, ?)',
            (fullname, email, hashed_password)
        )
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        raise Exception("Email already exists")

def get_user_by_email(email):
    """Get user by email from SQLite"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return {
            'id': user[0],
            'fullname': user[1],
            'email': user[2],
            'password': user[3],
            'created_at': user[4]
        }
    return None

def verify_user(email, password):
    """Verify user credentials"""
    user = get_user_by_email(email)
    if user and check_password_hash(user['password'], password):
        return user
    return None

def save_prediction(user_id, crop):
    """Save a new prediction to SQLite"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO predictions (user_id, crop) VALUES (?, ?)',
        (user_id, crop)
    )
    pred_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return pred_id

def get_user_predictions(user_id, limit=5):
    """Get recent predictions for a user from SQLite"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT * FROM predictions WHERE user_id = ? ORDER BY date DESC LIMIT ?',
        (user_id, limit)
    )
    predictions = cursor.fetchall()
    conn.close()
    
    result = []
    for pred in predictions:
        result.append({
            'id': pred[0],
            'user_id': pred[1],
            'crop': pred[2],
            'date': pred[3]
        })
    
    return result

# --- Expanded Translations Dictionary (Unchanged) ---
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
        'about_project': 'ரூட்லாஜிக் என்பது தொழில்நுட்பத்தின் மூலம் விவசாயத்தில் புரட்சியை ஏற்படுத்துவதற்காக அர்ப்பணிக்கப்பட்ட ஒரு திட்டமாகும். விவசாயிகளுக்கு தரவு சார்ந்த நுண்ணறிவுகளை வழங்குவதே எங்கள் குறிக்கோள், தகவலறிந்த முடிவுகளை எடுக்கவும், பயிர் விளைச்சலை மேம்படுத்தவும், நிலையான விவசாய நடைமுறைகளை ஊக்குவிக்கவும்.',
        'proceed_to_analysis': 'பகுப்பாய்விற்கு தொடரவும்', 'prediction_page': 'பயிர் கணிப்பு',
        'nitrogen': 'நைட்ரஜன் (N)', 'phosphorus': 'பாஸ்பரஸ் (P)', 'potassium': 'பொட்டாசியம் (K)',
        'temperature': 'வெப்பநிலை (°C)', 'humidity': 'ஈரப்பதம் (%)', 'ph': 'pH மதிப்பு',
        'rainfall': 'மழைப்பொழிவு (மிமீ)', 'predict': 'கணிக்கவும்', 'recommended_crop': 'பரிந்துரைக்கப்பட்ட பயிர்',
        'nutrient_deficiency': 'ஊட்டச்சத்து குறைபாடு கண்டறியப்பட்டது', 'no_deficiency': 'குறிப்பிடத்தக்க ஊட்டச்சத்து குறைபாடு எதுவும் கண்டறியப்படவில்லை.',
        'fertilizer_tips': 'உர ஆலோசனைகளைப் பெறுங்கள்', 'suggestions_page': 'உர ஆலோசனைகள்',
        'nitrogen_deficiency_tips': 'நைட்ரஜன் குறைபாட்டிற்கு, யூரியா, அம்மோனியம் நைட்ரேட் அல்லது கரிம உரத்தைப் பயன்படுத்தவும்.',
        'phosphorus_deficiency_tips': 'பாஸ்பரஸ் குறைபாட்டிற்கு, சூப்பர் பாஸ்பேட், எலும்பு உணவு அல்லது ராக் பாஸ்பேட் பயன்படுத்தவும்.',
        'potassium_deficiency_tips': 'பொட்டாசியம் குறைபாட்டிற்கு, பொட்டாஷ், சல்பேட் ஆஃப் பொட்டாஷ் அல்லது மர சாம்பலைப் பயன்படுத்தவும்.',
        'welcome_back': 'மீண்டும் வருக!', 'email_address': 'மின்னஞ்சல் முகவரி', 'password': 'கடவுச்சொல்',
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

# --- Language-Aware Routes ---

@app.route('/')
def root():
    # Redirect to preferred language or default to 'en'
    lang = request.cookies.get('lang', 'en')
    return redirect(url_for('index', lang=lang))

@app.route('/<lang>')
def index(lang):
    t = get_locale(lang)
    resp = make_response(render_template('index.html', lang=lang, t=t))
    resp.set_cookie('lang', lang) # Remember language choice in a cookie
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
            session['user_name'] = user['fullname']
            flash(t['logged_in_successfully'], 'success')
            return redirect(url_for('dashboard', lang=lang))
        else:
            flash(t['invalid_credentials'], 'error')
    
    resp = make_response(render_template('login.html', lang=lang, t=t))
    resp.set_cookie('lang', lang)
    return resp

@app.route('/<lang>/signup', methods=['GET', 'POST'])
def signup(lang):
    t = get_locale(lang)
    if request.method == 'POST':
        fullname = request.form['fullname']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if len(password) < 6:
            flash(t['password_min_length'], 'error')
        elif password != confirm_password:
            flash(t['passwords_no_match'], 'error')
        else:
            try:
                create_user(fullname, email, password)
                flash(t['account_created_successfully'], 'success')
                return redirect(url_for('login', lang=lang))
            except Exception as e:
                if "Email already exists" in str(e):
                    flash(t['email_exists'], 'error')
                else:
                    flash(f"Error: {e}", 'error')
    
    resp = make_response(render_template('signup.html', lang=lang, t=t))
    resp.set_cookie('lang', lang)
    return resp

@app.route('/<lang>/logout')
def logout(lang):
    session.clear()
    flash(translations[lang]['logged_out_successfully'], 'success')
    return redirect(url_for('index', lang=lang))

@app.route('/<lang>/dashboard')
@login_required
def dashboard(lang):
    t = get_locale(lang)
    user_id = session['user_id']
    predictions = get_user_predictions(user_id)
    
    resp = make_response(render_template('dashboard.html', lang=lang, t=t, predictions=predictions))
    resp.set_cookie('lang', lang)
    return resp

@app.route('/<lang>/prediction', methods=['GET', 'POST'])
@login_required
def prediction(lang):
    t = get_locale(lang)
    if request.method == 'POST':
        try:
            # Get form data
            nitrogen = float(request.form['nitrogen'])
            phosphorus = float(request.form['phosphorus'])
            potassium = float(request.form['potassium'])
            temperature = float(request.form['temperature'])
            humidity = float(request.form['humidity'])
            ph = float(request.form['ph'])
            rainfall = float(request.form['rainfall'])
            
            # Prepare input for model
            input_data = np.array([[nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall]])
            input_scaled = scaler.transform(input_data)
            
            # Make prediction
            prediction_result = model.predict(input_scaled)[0]
            
            # Save prediction to database
            user_id = session['user_id']
            save_prediction(user_id, prediction_result)
            
            # Determine nutrient deficiency
            deficiency = []
            if nitrogen < 50:
                deficiency.append('nitrogen')
            if phosphorus < 50:
                deficiency.append('phosphorus')
            if potassium < 50:
                deficiency.append('potassium')
            
            resp = make_response(render_template('result.html', 
                                              lang=lang, 
                                              t=t, 
                                              crop=prediction_result, 
                                              deficiency=deficiency,
                                              nitrogen=nitrogen,
                                              phosphorus=phosphorus,
                                              potassium=potassium))
            resp.set_cookie('lang', lang)
            return resp
            
        except ValueError:
            flash('Please enter valid numeric values for all fields.', 'error')
        except Exception as e:
            flash(f'An error occurred: {e}', 'error')
    
    resp = make_response(render_template('prediction.html', lang=lang, t=t))
    resp.set_cookie('lang', lang)
    return resp

@app.route('/<lang>/suggestions')
@login_required
def suggestions(lang):
    t = get_locale(lang)
    resp = make_response(render_template('suggestions.html', lang=lang, t=t))
    resp.set_cookie('lang', lang)
    return resp

if __name__ == '__main__':
    print("🚀 Starting RootLogic with SQLite database...")
    print("📝 Note: This is a temporary SQLite version while we fix MongoDB connection issues")
    print("🌐 Your webpage will be available at: http://localhost:5000")
    print("🔧 To switch back to MongoDB later, use the original app.py")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
