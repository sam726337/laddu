import os
from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from src.chatbot import Chatbot

app = Flask(__name__)
app.secret_key = os.urandom(24)

# In-memory user storage (for demonstration purposes)
users = {}

# Initialize our chatbot
try:
    chatbot = Chatbot()
except ValueError as e:
    print(e)
    # If the API key is not set, we should not start the app
    exit()

@app.route('/')
def index():
    """Render the main chat page."""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handles user login."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = users.get(username)
        if user and check_password_hash(user['password_hash'], password):
            session['username'] = username
            return redirect(url_for('index'))
        return 'Invalid username or password'
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handles user registration."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users:
            return 'Username already exists'
        users[username] = {'password_hash': generate_password_hash(password)}
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logs the user out."""
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/chat', methods=['POST'])
def chat():
    """Handles sending messages to the chatbot."""
    if 'username' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    user_message = data.get('message')
    session_id = data.get('session_id')

    if not all([user_message, session_id]):
        return jsonify({"error": "Message and session ID are required"}), 400

    bot_response = chatbot.send_message(session_id, user_message)
    return jsonify({"response": bot_response})



@app.route('/init_chat', methods=['POST'])
def init_chat():
    """Initializes a new chat session."""
    if 'username' not in session:
        return jsonify({"error": "Unauthorized"}), 401

    session_id = request.json.get('session_id')
    if not session_id:
        return jsonify({"error": "Session ID is required"}), 400

    initial_greeting = chatbot.start_new_session(session_id)
    return jsonify({"response": initial_greeting})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)