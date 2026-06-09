from flask import Flask, render_template, request, jsonify, session, send_from_directory, redirect, url_for, flash
from flask_cors import CORS
from datetime import datetime
import openai
import logging
import os
from functools import wraps

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

try:
    import mysql.connector
except ImportError:
    mysql = None

# Initialize Flask app
app = Flask(__name__, static_url_path='/static')
app.secret_key = os.urandom(24)  # Use a secure random key for session

# Enable CORS for frontend communication
CORS(app)

load_dotenv()
# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# OpenAI API Key (read from environment for security)
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY
else:
    # API key missing — AI endpoints will return a 503 until configured
    logger.warning('OPENAI_API_KEY not set in environment; AI features disabled.')

MYSQL_CONFIG = {
    'host': os.environ.get('MYSQL_HOST', '127.0.0.1'),
    'user': os.environ.get('MYSQL_USER', 'root'),
    'password': os.environ.get('MYSQL_PASSWORD', ''),
    'database': os.environ.get('MYSQL_DATABASE', 'edusync'),
    'port': int(os.environ.get('MYSQL_PORT', '3306')),
}


def get_db_connection():
    if mysql is None:
        raise RuntimeError('mysql-connector-python is not installed')
    return mysql.connector.connect(**MYSQL_CONFIG)


def init_db():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(120) NOT NULL,
                email VARCHAR(190) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role ENUM('Teacher', 'Student', 'Parent') NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS contact_messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(120) NOT NULL,
                email VARCHAR(190) NOT NULL,
                subject VARCHAR(160) NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS gpa_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                semester_label VARCHAR(60) DEFAULT NULL,
                gpa DECIMAL(3,2) NOT NULL,
                notes TEXT DEFAULT NULL,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_gpa_records_user
                    FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                grade_level VARCHAR(10) NOT NULL,
                subject VARCHAR(60) NOT NULL,
                score INT NOT NULL,
                total_questions INT NOT NULL,
                attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_quiz_attempts_user
                    FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS flashcard_progress (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                grade_level VARCHAR(10) NOT NULL,
                subject VARCHAR(60) NOT NULL,
                cards_reviewed INT NOT NULL DEFAULT 0,
                cards_mastered INT NOT NULL DEFAULT 0,
                last_reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_flashcard_progress_user
                    FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS streak_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                activity_date DATE NOT NULL,
                streak_count INT NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY unique_user_activity_date (user_id, activity_date),
                CONSTRAINT fk_streak_logs_user
                    FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS ai_chat_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT DEFAULT NULL,
                role ENUM('user', 'assistant') NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_ai_chat_history_user
                    FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE SET NULL
            )
            """
        )
        connection.commit()
        cursor.close()
        connection.close()
    except Exception as exc:
        logger.error('Database init failed: %s', exc)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('sign_in_page'))
        return view(*args, **kwargs)

    return wrapped


# Inject common variables into Jinja templates
@app.context_processor
def inject_now():
    try:
        return {
            'now': datetime.utcnow(),
            'user_name': session.get('full_name') or session.get('email'),
            'user_role': session.get('role'),
        }
    except Exception:
        return {'now': datetime.now(), 'user_name': None, 'user_role': None}


@app.route('/sign-in')
def sign_in_page():
    return render_template('Sign-in.html', show_ai=False, public_page=True)


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('sign_in_page'))

# --------- Routes ---------
@app.route('/')
def index():
    return render_template('landing.html', show_ai=False, public_page=True)


@app.route('/landing')
def landing_page():
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', show_ai=True)


@app.route('/home')
def home_alias():
    return redirect(url_for('index'))

@app.route('/sign-up')
def sign_up_page():
    return render_template('Sign-up.html', show_ai=False, public_page=True)

@app.route('/grade_tracker')
@login_required
def grade_tracker():
    return render_template('grade_tracker.html', show_ai=True)

@app.route('/syllabus')
@login_required
def syllabus():
    return render_template('syllabus.html', show_ai=True)

@app.route('/quiz')
@login_required
def quiz():
    return render_template('quiz.html', show_ai=False)

@app.route('/ai_tutor')
@login_required
def ai_tutor():
    return render_template('ai_tutor.html', show_ai=True)

@app.route('/flashcards')
@login_required
def flashcards():
    return render_template('flashcards.html', show_ai=False)

@app.route('/connect')
@login_required
def connect():
    return render_template('connect.html', show_ai=True)


@app.route('/about')
def about():
    return render_template('about.html', show_ai=False, public_page=True)


@app.route('/contact')
def contact():
    return render_template('contact.html', show_ai=False, public_page=True)

@app.route('/quiz/<grade>/<subject>')
def quiz_page(grade, subject):
    return render_template(f'grade_{grade}/{subject}_quiz.html', show_ai=False)

@app.route('/flashcards/<grade>/<subject>')
def flashcards_page(grade, subject):
    return render_template(f'grade_{grade}/{subject}_flashcards.html', show_ai=False)

@app.route('/content/<path:filename>')
def content(filename):
    return send_from_directory('content', filename)

# --------- API Endpoints ---------
@app.route('/api/sign_up', methods=['POST'])
def sign_up():
    try:
        data = request.get_json(force=True)
        full_name = (data.get('full_name') or '').strip()
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        role = (data.get('role') or '').strip().title()

        if role not in {'Teacher', 'Student', 'Parent'}:
            return jsonify({'success': False, 'message': 'Select a valid role.'}), 400
        if not full_name or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required.'}), 400

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute('SELECT id FROM users WHERE email = %s', (email,))
        if cursor.fetchone():
            cursor.close()
            connection.close()
            return jsonify({'success': False, 'message': 'Email already registered.'}), 409

        cursor.execute(
            'INSERT INTO users (full_name, email, password_hash, role) VALUES (%s, %s, %s, %s)',
            (full_name, email, generate_password_hash(password), role),
        )
        user_id = cursor.lastrowid
        connection.commit()
        cursor.close()
        connection.close()
        session['user_id'] = user_id
        session['full_name'] = full_name
        session['email'] = email
        session['role'] = role
        return jsonify({'success': True, 'message': 'Signup successful!', 'redirect': url_for('loading')})
    except Exception as exc:
        logger.error('Signup failed: %s', exc)
        return jsonify({'success': False, 'message': 'Signup failed.'}), 500


@app.route('/api/sign_in', methods=['POST'])
def sign_in():
    try:
        data = request.get_json(force=True)
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        login_name = (data.get('login_name') or '').strip()
        role = (data.get('role') or '').strip().title()

        if role not in {'Teacher', 'Student', 'Parent'}:
            return jsonify({'success': False, 'message': 'Select a valid role.'}), 400
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password are required.'}), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE email = %s AND role = %s LIMIT 1', (email, role))
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'success': False, 'message': 'Invalid credentials.'}), 401

        session['user_id'] = user['id']
        session['full_name'] = login_name or user['full_name']
        session['email'] = user['email']
        session['role'] = user['role']
        return jsonify({'success': True, 'message': 'Login successful.', 'redirect': url_for('loading')})
    except Exception as exc:
        logger.error('Login failed: %s', exc)
        return jsonify({'success': False, 'message': 'Login failed.'}), 500


@app.route('/api/contact', methods=['POST'])
def contact_submit():
    try:
        data = request.get_json(force=True)
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip().lower()
        subject = (data.get('subject') or '').strip()
        message = (data.get('message') or '').strip()

        if not all([name, email, subject, message]):
            return jsonify({'success': False, 'message': 'All contact fields are required.'}), 400

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            'INSERT INTO contact_messages (name, email, subject, message) VALUES (%s, %s, %s, %s)',
            (name, email, subject, message),
        )
        connection.commit()
        cursor.close()
        connection.close()
        return jsonify({'success': True, 'message': 'Thanks! We received your message.'})
    except Exception as exc:
        logger.error('Contact form failed: %s', exc)
        return jsonify({'success': False, 'message': 'Unable to submit contact form.'}), 500


@app.route('/loading')
@login_required
def loading():
    return render_template('loading.html', show_ai=False)

@app.route('/api/ai_assistant', methods=['POST'])
def ai_assistant():
    """Handles AI assistant requests."""
    try:
        data = request.get_json()
        if not data or "message" not in data:
            logger.error("Invalid request: message missing")
            return jsonify({'error': 'Invalid request, message missing'}), 400

        user_input = data['message'].strip()
        if not user_input:
            logger.error("Invalid request: empty message")
            return jsonify({'error': 'Message cannot be empty'}), 400

        logger.debug(f"Processing user input: {user_input}")

        if not OPENAI_API_KEY:
            logger.error('AI request blocked: OPENAI_API_KEY not configured')
            return jsonify({'error': 'AI service is not configured on the server.'}), 503

        # OpenAI API Call
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful AI tutor assistant."},
                {"role": "user", "content": user_input}
            ],
            temperature=0.7,
            max_tokens=150
        )

        response_text = response.choices[0].message['content']
        logger.debug(f"AI response: {response_text}")

        return jsonify({
            'response': response_text,
            'status': 'success'
        })

    except Exception as e:
        logger.error(f"Error in AI assistant: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/track_gpa', methods=['POST'])
def track_gpa():
    """Receives GPA history from frontend and updates session storage."""
    try:
        data = request.json
        gpa_history = data.get("gpa_history", [])
        session["gpa_history"] = gpa_history  # Store in session

        # Analyze GPA data and generate suggestions
        gpa_analysis = analyze_gpa(gpa_history)

        return jsonify({"message": gpa_analysis, "gpa_history": gpa_history})

    except Exception as e:
        logger.error(f"GPA Tracking Error: {e}")
        return jsonify({"error": str(e)}), 500

def analyze_gpa(gpa_history):
    """Analyzes GPA history and generates suggestions based on increases and decreases."""
    if not gpa_history:
        return "No GPA data available for analysis."

    suggestions = []
    for i in range(1, len(gpa_history)):
        if gpa_history[i] > gpa_history[i - 1]:
            suggestions.append(f"Great job! Your GPA increased from {gpa_history[i - 1]} to {gpa_history[i]}. Keep up the good work!")
        elif gpa_history[i] < gpa_history[i - 1]:
            suggestions.append(f"Your GPA decreased from {gpa_history[i - 1]} to {gpa_history[i]}. Consider reviewing the subjects where you struggled and seek help if needed.")
        else:
            suggestions.append(f"Your GPA remained the same at {gpa_history[i]}. Consistency is key, but always strive for improvement.")

    return " ".join(suggestions)

@app.route('/api/streak', methods=['GET', 'POST'])
def handle_streak():
    """Tracks and updates user streaks."""
    try:
        if 'streak' not in session:
            session['streak'] = 0
        session['streak'] += 1
        return jsonify({'streak': session['streak']})
    except Exception as e:
        logger.error(f"Error in Streak API: {e}")
        return jsonify({"error": str(e)}), 500

# --------- Run the Flask App ---------
if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=3000)