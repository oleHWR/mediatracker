from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

#creates the database and adds an admin user if it doesn't exist
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        hashed_pw = generate_password_hash('1234')
        admin_user = User(email='admin@example.com', username='admin', password_hash=hashed_pw)
        db.session.add(admin_user)
        db.session.commit()

@app.route('/api/login', methods=['POST'])
def login():
#coordinates login requests, checks credentials, and returns a success or failure response
    data = request.get_json()
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')

    user = None
    if email:
        user = User.query.filter_by(email=email).first()
    elif username:
        user = User.query.filter_by(username=username).first()

    if user and check_password_hash(user.password_hash, password):
        return jsonify({
            "success": True, 
            "message": f"Willkommen zurück, {user.username}!",
            "username": user.username
        }), 200
    else:
        return jsonify({
            "success": False, 
            "message": "Falscher Benutzername oder falsches Passwort."
        }), 401

@app.route('/api/register', methods=['POST'])
def register():
#coordinates registration requests, checks for existing users, hashes the password, and creates a new user in the database
    data = request.get_json()
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')

    if not email or not username or not password:
        return jsonify({"success": False, "message": "E-Mail, Benutzername und Passwort sind erforderlich."}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"success": False, "message": "Benutzername ist bereits vergeben."}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "E-Mail ist bereits vergeben."}), 400

    hashed_pw = generate_password_hash(password)
    new_user = User(email=email, username=username, password_hash=hashed_pw)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"success": True, "message": "Registrierung erfolgreich!"}), 201

if __name__ == '__main__':
    app.run(debug=True, port=5000)