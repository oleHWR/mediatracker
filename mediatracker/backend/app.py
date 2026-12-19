from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)


with app.app_context():
    db.create_all()


@app.post("/api/login")
def login():
    data = request.get_json()
    name = (data.get("email") or data.get("username") or "").strip()
    password = data.get("password") or ""

    user = User.query.filter_by(email=name).first()
    if not user:
        user = User.query.filter_by(username=name).first()

    if not user or not check_password_hash(user.password_hash, password):
        return {"success": False, "message": "Incorrect username, email or password."}, 401

    return {"success": True, "username": user.username}


@app.post("/api/register")
def register():
    data = request.get_json()
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password")

    if not username or not email or not password:
        return {"success": False, "message": "Please fill in all fields."}, 400
    if User.query.filter_by(username=username).first():
        return {"success": False, "message": "Username already taken."}, 400
    if User.query.filter_by(email=email).first():
        return {"success": False, "message": "Email already registered."}, 400

    user = User(username=username, email=email, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.commit()
    return {"success": True, "message": "Account created."}, 201


if __name__ == "__main__":
    app.run()
