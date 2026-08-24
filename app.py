import os
import re
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# ==============================================================================
# 1. APPLICATION CONFIGURATION & SESSION SECURITY
# ==============================================================================
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-super-secret-key-change-in-production'

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Ensure the database directory exists
os.makedirs(os.path.join(BASE_DIR, 'database'), exist_ok=True)
DB_PATH = os.path.join(BASE_DIR, 'database', 'authshield.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Session Hardening
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# Note: SESSION_COOKIE_SECURE = True should be used in production (requires HTTPS)

db = SQLAlchemy(app)

# ==============================================================================
# 2. BRUTE-FORCE PROTECTION CONSTANTS (Phase 4)
# ==============================================================================
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15

# ==============================================================================
# 3. DATABASE MODEL
# ==============================================================================
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    failed_attempts = db.Column(db.Integer, default=0, nullable=False)
    locked_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

# ==============================================================================
# 4. HELPER FUNCTIONS
# ==============================================================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def is_password_complex(password):
    if len(password) < 8: return False
    if not re.search(r"[A-Z]", password): return False
    if not re.search(r"[a-z]", password): return False
    if not re.search(r"\d", password): return False
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password): return False
    return True

# ==============================================================================
# 5. AUTHENTICATION ROUTES
# ==============================================================================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    # Redirect already authenticated users
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            flash('Please enter both username and password.', 'error')
            return render_template('login.html')

        # 1. Find account
        user = User.query.filter_by(username=username).first()

        # If user doesn't exist, generic message prevents account enumeration
        if not user:
            flash('Invalid username or password.', 'error')
            return render_template('login.html')

        # Current timezone-aware UTC time
        now = datetime.now(timezone.utc)

        # 2. Check lockout status
        if user.locked_until:
            # SQLite strips timezone info, so we must safely restore it to compare with UTC now
            if user.locked_until.tzinfo is None:
                user.locked_until = user.locked_until.replace(tzinfo=timezone.utc)

            if now < user.locked_until:
                # Still locked - reject authentication entirely
                remaining_seconds = int((user.locked_until - now).total_seconds())
                return render_template('login.html', locked=True, remaining_seconds=remaining_seconds)
            else:
                # Lockout expired - clean up the state
                user.failed_attempts = 0
                user.locked_until = None
                db.session.commit()

        # 3. Verify password
        if check_password_hash(user.password_hash, password):
            # SUCCESS
            user.failed_attempts = 0
            user.locked_until = None
            user.last_login = now
            db.session.commit()

            # Prevent session fixation by clearing old session data
            session.clear()
            session['user_id'] = user.id
            
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            # FAILURE
            user.failed_attempts += 1
            
            # 4. Threshold reached?
            if user.failed_attempts >= MAX_FAILED_ATTEMPTS:
                user.locked_until = now + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
                db.session.commit()
                
                remaining_seconds = LOCKOUT_DURATION_MINUTES * 60
                return render_template('login.html', locked=True, remaining_seconds=remaining_seconds)
            else:
                db.session.commit()
                flash('Invalid username or password.', 'error')
                return render_template('login.html')

    # GET request just renders the page
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        # 1. Validation
        if not username or not password or not confirm:
            flash('All fields are required.', 'error')
            return redirect(url_for('register'))

        if password != confirm:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('register'))

        if not is_password_complex(password):
            flash('Password does not meet complexity requirements.', 'error')
            return redirect(url_for('register'))

        # 2. Duplicate Check
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username is already taken.', 'error')
            return redirect(url_for('register'))

        # 3. Secure Hashing and Storage
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        
        new_user = User(username=username, password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful. You may now log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/logout')
def logout():
    # Invalidate session
    session.clear()
    flash('You have been securely logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Retrieve authenticated user data safely
    user = User.query.get(session['user_id'])
    
    # If user was deleted from DB but session remains
    if not user:
        session.clear()
        return redirect(url_for('login'))
        
    return render_template('dashboard.html', user=user)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='127.0.0.1', port=5000)