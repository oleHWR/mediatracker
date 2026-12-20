import os
import secrets

from flask import Flask, abort, request, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
db = SQLAlchemy(app)

STATUSES = ("Plan to Watch", "Watching", "On Hold", "Dropped", "Completed")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)


class Entry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    watched = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    score = db.Column(db.Integer)

    def to_dict(self):
        """entry fields for the library"""
        return {
            "id": self.id,
            "title": self.title,
            "type": self.type,
            "status": self.status,
            "watched": self.watched,
            "total": self.total,
            "score": self.score
        }


with app.app_context():
    db.create_all()


@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(404)
def api_error(error):
    """json error response"""
    return {"success": False, "message": error.description}, error.code


def read_form():
    """form data from the request"""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, "Expected a JSON object.")
    return data


@app.post("/api/register")
def register():
    """account registration"""
    data = read_form()
    for field in ("username", "email", "password"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            abort(400, "Please fill in all fields.")

    username = data["username"].strip()
    email = data["email"].strip()
    if len(username) > 80 or "@" in username:
        abort(400, "Choose a username up to 80 characters without @.")
    if len(email) > 120 or " " in email or email.count("@") != 1:
        abort(400, "Enter a valid email address.")
    if email.startswith("@") or email.endswith("@"):
        abort(400, "Enter a valid email address.")
    if User.query.filter_by(username=username).first():
        abort(400, "Username already taken.")
    if User.query.filter_by(email=email).first():
        abort(400, "Email already registered.")

    password_hash = generate_password_hash(data["password"])
    user = User(username=username, email=email, password_hash=password_hash)
    db.session.add(user)
    db.session.commit()
    return {"success": True, "message": "Account created."}, 201


@app.post("/api/login")
def login():
    """login with username or email"""
    data = read_form()
    name = data.get("email") or data.get("username")
    password = data.get("password")
    if not isinstance(name, str) or not isinstance(password, str):
        abort(401, "Enter your username or email and password.")

    user = User.query.filter_by(email=name.strip()).first()
    if not user:
        user = User.query.filter_by(username=name.strip()).first()
    if not user or not check_password_hash(user.password_hash, password):
        abort(401, "Incorrect username, email or password.")

    session.clear()
    session["user_id"] = user.id
    return {"success": True, "username": user.username}


@app.get("/api/session")
def current_session():
    """username for the current session"""
    username = None
    if "user_id" in session:
        user = db.session.get(User, session["user_id"])
        if user:
            username = user.username
    return {"username": username}


@app.post("/api/logout")
def logout():
    """end session"""
    session.clear()
    return "", 204


def current_user_id():
    """login check for private entries"""
    if "user_id" not in session:
        abort(401, "Please log in.")
    return session["user_id"]


def update_fields(entry):
    """validation for new and edited entries"""
    data = read_form()
    allowed_fields = ("title", "type", "status", "watched", "total", "score")
    if not data:
        abort(400, "Invalid entry fields.")
    for field in data:
        if field not in allowed_fields:
            abort(400, "Invalid entry fields.")

    # keep unchanged values on partial updates
    title = data.get("title", entry.title)
    media_type = data.get("type", entry.type)
    status = data.get("status", entry.status)
    watched = data.get("watched", entry.watched)
    total = data.get("total", entry.total)
    score = data.get("score", entry.score)

    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 200:
        abort(400, "Enter a title of 1 to 200 characters.")
    if media_type not in ("Movie", "Series") or status not in STATUSES:
        abort(400, "Choose a valid type and status.")
    if type(total) is not int or not 1 <= total <= 2147483647:
        abort(400, "Enter a positive whole number of episodes.")
    if media_type == "Movie" and total != 1:
        abort(400, "A movie counts as one episode.")
    if type(watched) is not int or not 0 <= watched <= total:
        abort(400, "Progress must be a whole number between zero and the total.")
    if score is not None and (type(score) is not int or not 1 <= score <= 10):
        abort(400, "Leave the score blank or enter a whole number from 1 to 10.")

    entry.title = title.strip()
    entry.type = media_type
    entry.status = status
    entry.watched = watched
    entry.total = total
    entry.score = score


@app.get("/api/entries")
def list_entries():
    """personal library in alphabetical order"""
    entries = Entry.query.filter_by(user_id=current_user_id())
    entries = entries.order_by(Entry.title.collate("NOCASE"), Entry.id).all()
    result = []
    for entry in entries:
        result.append(entry.to_dict())
    return result


@app.post("/api/entries")
def add_entry():
    """new library entry"""
    entry = Entry(user_id=current_user_id())
    update_fields(entry)
    db.session.add(entry)
    db.session.commit()
    return entry.to_dict(), 201


@app.route("/api/entries/<int:entry_id>", methods=["GET", "PATCH", "DELETE"])
def entry_details(entry_id):
    """details, edits and deletion for one entry"""
    entries = Entry.query.filter_by(user_id=current_user_id(), id=entry_id)
    entry = entries.first_or_404(description="Entry not found.")
    if request.method == "DELETE":
        db.session.delete(entry)
        db.session.commit()
        return "", 204
    if request.method == "PATCH":
        update_fields(entry)
        db.session.commit()
    return entry.to_dict()


if __name__ == "__main__":
    app.run()
