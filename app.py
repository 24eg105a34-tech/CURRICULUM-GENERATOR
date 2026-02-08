from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from database import init_db, get_db
from ai_module import generate_curriculum
import json
import os

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# Initialize database
init_db(app)

@app.route('/')
def home():
    return send_from_directory('.', 'home.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    full_name = data.get('fullName')
    email = data.get('email')
    role = data.get('role')
    password = data.get('password')

    if not all([full_name, email, role, password]):
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        db = get_db()
        # Check if user exists
        user = db.execute('SELECT * FROM consumers WHERE email = ?', (email,)).fetchone()
        if user:
            return jsonify({'error': 'User already exists'}), 409

        db.execute(
            'INSERT INTO consumers (full_name, email, role, password) VALUES (?, ?, ?, ?)',
            (full_name, email, role, password)
        )
        db.commit()
        return jsonify({'status': 'registered'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username') # Frontend sends username, but acts as email or we check both? 
    # Login form input name is 'username' but placeholder says 'qa_tester_01'. 
    # Register form asks for email. 
    # Let's assume username field matches 'email' or 'full_name'.
    # For simplicity, let's treat the 'username' input as 'email' or match against 'email'.
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Missing credentials'}), 400

    db = get_db()
    # allow login by email
    user = db.execute('SELECT * FROM consumers WHERE email = ?', (username,)).fetchone()
    
    if user and user['password'] == password: # In real world, hash passwords!
        return jsonify({
            'status': 'success',
            'user': {
                'fullName': user['full_name'],
                'email': user['email'],
                'role': user['role']
            }
        })
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/generate', methods=['POST'])
def generate():
    data = request.json
    course = data.get('course')
    level = data.get('level')
    domain = data.get('domain')
    duration = data.get('duration')
    model = data.get('model', 'llama3')

    if not all([course, level, domain, duration]):
        return jsonify({'error': 'Missing required fields'}), 400

    topics = generate_curriculum(course, level, domain, duration, model)
    
    return jsonify({
        'course': course,
        'level': level,
        'domain': domain,
        'duration': duration,
        'topics': topics
    })

@app.route('/api/save', methods=['POST'])
def save_curriculum():
    data = request.json
    user_email = data.get('user_email')
    course = data.get('course')
    level = data.get('level')
    domain = data.get('domain')
    duration = data.get('duration')
    topics = data.get('topics') # Expecting list
    
    if not all([user_email, course, topics]):
        return jsonify({'error': 'Missing data'}), 400
        
    try:
        db = get_db()
        db.execute(
            'INSERT INTO curriculums (user_email, course, level, domain, duration, topics) VALUES (?, ?, ?, ?, ?, ?)',
            (user_email, course, level, domain, duration, json.dumps(topics))
        )
        db.commit()
        return jsonify({'status': 'saved'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
