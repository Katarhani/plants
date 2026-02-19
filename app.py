import os
from flask import Flask, request, jsonify, session
from flask_login import LoginManager, login_user, logout_user, current_user
from flask_cors import CORS
from models import db, User
from config import Config

os.makedirs('uploads', exist_ok=True)

app = Flask(__name__)
app.config.from_object(Config)
app.config['SECRET_KEY'] = 'super-secret-key-12345'
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

CORS(app, 
     supports_credentials=True, 
     origins=["http://localhost:5173"],
     allow_headers=["Content-Type", "Authorization"],
     expose_headers=["Set-Cookie"])

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({'error': 'Не авторизован'}), 401

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Нет данных'}), 400
    
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not username or not email or not password:
        return jsonify({'error': 'Все поля обязательны'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Пользователь с таким именем уже существует'}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Пользователь с таким email уже существует'}), 400
    
    try:
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Регистрация успешна'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Ошибка сервера: {str(e)}'}), 500

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Нет данных'}), 400
    
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Имя пользователя и пароль обязательны'}), 400
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.check_password(password):
        login_user(user, remember=True)
        session.permanent = True
        response = jsonify({'success': True, 'message': 'Вход выполнен', 'user': {'id': user.id, 'username': user.username, 'email': user.email}})
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:5173')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        return response, 200
    else:
        return jsonify({'error': 'Неверное имя пользователя или пароль'}), 401

@app.route('/profile', methods=['GET'])
def profile():
    if not current_user.is_authenticated:
        return jsonify({'error': 'Не авторизован'}), 401
    return jsonify({'id': current_user.id, 'username': current_user.username, 'email': current_user.email, 'created_at': current_user.created_at.isoformat() if current_user.created_at else None}), 200

@app.route('/check-auth', methods=['GET'])
def check_auth():
    if current_user.is_authenticated:
        return jsonify({'authenticated': True, 'user': {'id': current_user.id, 'username': current_user.username, 'email': current_user.email}}), 200
    return jsonify({'authenticated': False}), 200

@app.route('/logout', methods=['POST'])
def logout():
    if not current_user.is_authenticated:
        return jsonify({'error': 'Не авторизован'}), 401
    username = current_user.username
    logout_user()
    response = jsonify({'success': True, 'message': f'До свидания, {username}!'})
    response.headers.add('Access-Control-Allow-Origin', 'http://localhost:5173')
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response, 200

@app.route('/upload', methods=['POST'])
def upload_image():
    if not current_user.is_authenticated:
        return jsonify({'error': 'Не авторизован'}), 401
    if 'image' not in request.files:
        return jsonify({'error': 'Файл не выбран'}), 400
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'Файл не выбран'}), 400
    filename = f"user_{current_user.id}_{file.filename}"
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    return jsonify({'success': True, 'message': 'Изображение загружено', 'filename': filename, 'disease': 'Мучнистая роса', 'confidence': '95%'}), 200

@app.route('/history', methods=['GET'])
def get_history():
    if not current_user.is_authenticated:
        return jsonify({'error': 'Не авторизован'}), 401
    history = [{'id': 1, 'date': '2024-01-15', 'disease': 'Мучнистая роса', 'confidence': 98}]
    return jsonify(history), 200

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)