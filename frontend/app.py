from flask import Flask, render_template, request, redirect, url_for, session, flash
import numpy as np
import pandas as pd
import joblib
from tensorflow.keras.models import load_model
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production!

# # Database setup
# def init_db():
#     conn = sqlite3.connect('fraud_detection.db')
#     cursor = conn.cursor()
    
#     # Drop the old users table if it exists with the old schema
#     cursor.execute('DROP TABLE IF EXISTS users')
    
#     # Create new users table with only email
#     cursor.execute('''
#     CREATE TABLE users (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         email TEXT UNIQUE NOT NULL,
#         password TEXT NOT NULL,
#         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#     )
#     ''')
    
#     # Transaction history table
#     cursor.execute('''
#     CREATE TABLE IF NOT EXISTS transactions (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         user_id INTEGER,
#         step REAL,
#         type TEXT,
#         amount REAL,
#         oldbalanceOrg REAL,
#         newbalanceOrig REAL,
#         oldbalanceDest REAL,
#         newbalanceDest REAL,
#         prediction REAL,
#         is_fraud INTEGER,
#         timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
#         FOREIGN KEY (user_id) REFERENCES users (id)
#     )
#     ''')
    
#     conn.commit()
#     conn.close()

def init_db():
    conn = sqlite3.connect('fraud_detection.db')
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            step REAL,
            type TEXT,
            amount REAL,
            oldbalanceOrg REAL,
            newbalanceOrig REAL,
            oldbalanceDest REAL,
            newbalanceDest REAL,
            prediction REAL,
            is_fraud INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    conn.commit()
    conn.close()







# Helper function to check if user is logged in
def is_logged_in():
    return 'user_id' in session

# Helper function to load model and scaler based on transaction type
def load_model_and_scaler(txn_type):
    try:
        model = load_model(f"{txn_type.lower()}_lstm.h5")
        scaler = joblib.load(f"{txn_type.lower()}_scaler.pkl")
        return model, scaler
    except Exception as e:
        print(f"Error loading model or scaler for {txn_type}: {e}")
        return None, None

# Routes
@app.route('/')
def home():
    """Landing page - shows general information and links to login/signup"""
    return render_template('home.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     """Login page for existing users"""
#     if request.method == 'POST':
#         email = request.form['email']
#         password = request.form['password']
        
#         print(f"Login attempt with email: {email}")  # Debug line
        
#         conn = sqlite3.connect('fraud_detection.db')
#         cursor = conn.cursor()
        
#         cursor.execute('SELECT id, password FROM users WHERE email = ?', (email,))
#         user = cursor.fetchone()
        
#         print(f"User found: {user}")  # Debug line
        
#         conn.close()
        
#         if user and check_password_hash(user[1], password):
#             session['user_id'] = user[0]
#             session['email'] = email
#             flash('Login successful!', 'success')
#             return redirect(url_for('index'))
#         else:
#             flash('Invalid email or password', 'error')
    
#     return render_template('login.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page for existing users"""
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password'].strip()

        print(f"Login attempt with email: {email}")

        conn = sqlite3.connect('fraud_detection.db')
        cursor = conn.cursor()

        cursor.execute("SELECT id, password FROM users WHERE email=?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            session['email'] = email
            flash("Login successful!", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid email or password", "error")

    return render_template('login.html')



# @app.route('/signup', methods=['GET', 'POST'])
# def signup():
#     """Registration page for new users"""
#     if request.method == 'POST':
#         email = request.form['email']
#         password = request.form['password']
        
#         print(f"Signup attempt with email: {email}")  # Debug line
        
#         if not email or not password:
#             flash('All fields are required', 'error')
#             return render_template('signup.html')
        
#         # Check if email is valid (basic validation)
#         if '@' not in email or '.' not in email:
#             flash('Please enter a valid email address', 'error')
#             return render_template('signup.html')
        
#         hashed_password = generate_password_hash(password)
        
#         try:
#             conn = sqlite3.connect('fraud_detection.db')
#             cursor = conn.cursor()
            
#             # Check if email already exists
#             cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
#             existing_user = cursor.fetchone()
            
#             if existing_user:
#                 print(f"Email already exists: {email}")  # Debug line
#                 flash('This email is already registered', 'error')
#                 return render_template('signup.html')
            
#             # Insert new user
#             cursor.execute('INSERT INTO users (email, password) VALUES (?, ?)',
#                           (email, hashed_password))
            
#             conn.commit()
#             conn.close()
            
#             flash('Account created successfully! Please log in.', 'success')
#             return redirect(url_for('login'))
            
#         except sqlite3.IntegrityError as e:
#             print(f"Database error: {e}")  # Debug line
#             flash('This email is already registered', 'error')
#             return render_template('signup.html')
#         except Exception as e:
#             print(f"Unexpected error: {e}")  # Debug line
#             flash('An error occurred. Please try again.', 'error')
#             return render_template('signup.html')
    
#     return render_template('signup.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Registration page for new users"""
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password'].strip()
        
        print(f"Signup attempt with email: {email}")  # Debug line
        
        # Basic validation
        if not email or not password:
            flash('All fields are required', 'error')
            return render_template('signup.html')

        if '@' not in email or '.' not in email:
            flash('Invalid email format.', 'error')
            return render_template('signup.html')

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect('fraud_detection.db')
            cursor = conn.cursor()

            # Check if email exists
            cursor.execute("SELECT id FROM users WHERE email=?", (email,))
            existing_user = cursor.fetchone()

            if existing_user:
                flash("Email already registered!", "error")
                conn.close()
                return render_template('signup.html')

            # Insert new user
            cursor.execute(
                "INSERT INTO users (email, password) VALUES (?, ?)",
                (email, hashed_password)
            )

            conn.commit()
            conn.close()

            flash("Account created! Please log in.", "success")
            return redirect(url_for('login'))

        except Exception as e:
            print(f"Signup error: {e}")
            flash("Error during registration. Try again.", "error")
            return render_template('signup.html')

    return render_template('signup.html')




@app.route('/logout')
def logout():
    """Logs out the current user"""
    session.pop('user_id', None)
    session.pop('email', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('home'))

@app.route('/index')
def index():
    """Main dashboard after login - shows transaction form and statistics"""
    if not is_logged_in():
        flash('Please log in to access this page', 'error')
        return redirect(url_for('login'))
    
    # Get user's recent transactions for dashboard
    conn = sqlite3.connect('fraud_detection.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT COUNT(*) as total,
           SUM(CASE WHEN is_fraud = 1 THEN 1 ELSE 0 END) as fraud_count,
           SUM(amount) as total_amount
    FROM transactions
    WHERE user_id = ?
    ''', (session['user_id'],))
    
    stats = cursor.fetchone()
    conn.close()
    
    return render_template('index.html', 
                          email=session['email'],
                          total_transactions=stats[0] or 0,
                          fraud_transactions=stats[1] or 0,
                          total_amount=stats[2] or 0.0)

@app.route('/predict', methods=['POST'])
def predict():
    """Handles transaction prediction form submission"""
    if not is_logged_in():
        flash('Please log in to access this page', 'error')
        return redirect(url_for('login'))

    try:
        # Get form data
        txn_type = request.form['type'].strip().upper()
        
        if txn_type not in ["CREDIT", "DEBIT"]:
            flash('Invalid transaction type. Must be CREDIT or DEBIT.', 'error')
            return redirect(url_for('index'))
            
        step = float(request.form['step'])
        amount = float(request.form['amount'])
        oldbalanceOrg = float(request.form['oldbalanceOrg'])
        newbalanceOrig = float(request.form['newbalanceOrig'])
        oldbalanceDest = float(request.form['oldbalanceDest'])
        newbalanceDest = float(request.form['newbalanceDest'])
        
        # Load model and scaler based on transaction type
        model, scaler = load_model_and_scaler(txn_type)
        
        if model is None or scaler is None:
            flash(f'Model for {txn_type} transactions not available. Please try again later.', 'error')
            return redirect(url_for('index'))
        
        # Prepare input data
        sample = np.array([[step, amount, oldbalanceOrg, newbalanceOrig,
                            oldbalanceDest, newbalanceDest]])
        
        # Scale input data
        sample_scaled = scaler.transform(sample)
        
        # Reshape for LSTM input
        sample_scaled = sample_scaled.reshape((1, 1, sample_scaled.shape[1]))
        
        # Predict fraud probability
        pred_prob = model.predict(sample_scaled)[0][0]
        threshold = 0.5  # Using 0.5 as in your prediction code
        pred_label = 1 if pred_prob > threshold else 0
        
        # Save transaction to database
        conn = sqlite3.connect('fraud_detection.db')
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO transactions 
        (user_id, step, type, amount, oldbalanceOrg, newbalanceOrig, 
         oldbalanceDest, newbalanceDest, prediction, is_fraud)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            session['user_id'], step, txn_type, amount, oldbalanceOrg, 
            newbalanceOrig, oldbalanceDest, newbalanceDest, 
            float(pred_prob), pred_label
        ))
        
        conn.commit()
        conn.close()
        
        # Render result page
        return render_template(
            'result.html',
            pred_prob=pred_prob,
            pred_label=pred_label,
            transaction_data={
                "step": step,
                "type": txn_type,
                "amount": amount,
                "oldbalanceOrg": oldbalanceOrg,
                "newbalanceOrig": newbalanceOrig,
                "oldbalanceDest": oldbalanceDest,
                "newbalanceDest": newbalanceDest
            }
        )
        
    except Exception as e:
        flash(f'Error processing transaction: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/history')
def history():
    """Shows user's transaction history"""
    if not is_logged_in():
        flash('Please log in to access this page', 'error')
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('fraud_detection.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT step, type, amount, oldbalanceOrg, newbalanceOrig, 
           oldbalanceDest, newbalanceDest, prediction, is_fraud, timestamp
    FROM transactions
    WHERE user_id = ?
    ORDER BY timestamp DESC
    LIMIT 50
    ''', (session['user_id'],))
    
    transactions = cursor.fetchall()
    conn.close()
    
    return render_template('history.html', transactions=transactions)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)