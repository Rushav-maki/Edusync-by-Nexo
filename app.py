from flask import Flask, render_template, request, jsonify, session, send_from_directory
from flask_cors import CORS
from datetime import datetime
import openai
import logging
import os

# Initialize Flask app
app = Flask(__name__, static_url_path='/static')
app.secret_key = os.urandom(24)  # Use a secure random key for session

# Enable CORS for frontend communication
CORS(app)

# OpenAI API Key (🚨 Don't expose this in production)
OPENAI_API_KEY = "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"
openai.api_key = OPENAI_API_KEY

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# --------- Routes ---------
@app.route('/')
def index():
    return render_template('index.html', show_ai=True)

@app.route('/sign-up')
def sign_up_page():
    return render_template('sign-up.html', show_ai=True)

@app.route('/grade_tracker')
def grade_tracker():
    return render_template('grade_tracker.html', show_ai=True)

@app.route('/syllabus')
def syllabus():
    return render_template('syllabus.html', show_ai=True)

@app.route('/quiz')
def quiz():
    return render_template('quiz.html', show_ai=False)

@app.route('/ai_tutor')
def ai_tutor():
    return render_template('ai_tutor.html', show_ai=True)

@app.route('/flashcards')
def flashcards():
    return render_template('flashcards.html', show_ai=False)

@app.route('/connect')
def connect():
    return render_template('connect.html', show_ai=True)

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
    return jsonify({'success': True, 'message': 'Signup successful!'})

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
    app.run(debug=True, port=3000)