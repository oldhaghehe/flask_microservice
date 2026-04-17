import os
from flask import Flask, request, jsonify
from database import db
from models import User
from schemas import user_schema, users_schema, ValidationError

app = Flask(__name__)

# Подключение к БД (приоритет у переменной окружения, затем стандартное для Docker)
# Для локального запуска без Docker можно закомментировать первую строку и раскомментировать SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://user:password@db:5432/usersdb')
# Альтернатива для локального тестирования без Docker (SQLite):
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Создаём таблицы при запуске
with app.app_context():
    db.create_all()

# ============ 1. GET /users ============
@app.route('/users', methods=['GET'])
def get_users():
    """Получить всех пользователей"""
    users = User.query.all()
    return jsonify(users_schema.dump(users))

# ============ 2. GET /users/<id> ============
@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Получить пользователя по ID"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify(user_schema.dump(user))

# ============ 3. POST /users ============
@app.route('/users', methods=['POST'])
def create_user():
    """Создать нового пользователя"""
    # Валидация через Marshmallow
    try:
        data = user_schema.load(request.get_json())
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    # Проверка уникальности email
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(name=data['name'], email=data['email'])
    db.session.add(user)
    db.session.commit()
    
    return jsonify(user_schema.dump(user)), 201

# ============ 4. DELETE /users/<id> ============
@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Удалить пользователя по ID"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return '', 204

# ============ Health check ============
@app.route('/health', methods=['GET'])
def health():
    """Проверка работоспособности"""
    return jsonify({'status': 'ok'}), 200

# ============ Тестовый маршрут ============
@app.route('/test', methods=['GET'])
def test():
    """Проверка, что Flask работает"""
    return jsonify({'message': 'Flask работает!'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)