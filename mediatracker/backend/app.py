import os
import secrets

from email_validator import EmailNotValidError, validate_email
from flask import Flask, abort, g, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import BadRequest, HTTPException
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


@app.errorhandler(HTTPException)
def api_error(error):
    """json errors with the original http headers"""
    response = error.get_response()
    data = {
        "success": False,
        "error": error.name.lower().replace(" ", "_"),
        "message": error.description
    }
    if "error_field" in g:
        data["field"] = g.error_field
    if error.code == 401:
        response.headers["WWW-Authenticate"] = 'Session realm="MediaTracker"'
    if error.code == 500:
        db.session.rollback()
        data["message"] = "An unexpected server error occurred."

    response.set_data(app.json.dumps(data))
    response.content_type = "application/json"
    return response


def field_error(field, message, status=422):
    """field name for this request only"""
    g.error_field = field
    abort(status, message)


def read_form():
    """form data from the request"""
    if not request.get_data():
        abort(400, "Missing request body.")
    if not request.is_json:
        abort(415, "Content-Type must be application/json.")

    try:
        data = request.get_json()
    except BadRequest:
        abort(400, "Invalid JSON syntax.")
    if not isinstance(data, dict):
        abort(422, "Expected a JSON object.")
    return data


@app.post("/api/register")
def register():
    """account registration"""
    data = read_form()
    for field in ("username", "email", "password"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            field_error(field, "Please fill in all fields.")

    username = data["username"].strip()
    email = data["email"].strip()
    if len(username) > 80 or "@" in username:
        field_error("username", "Choose a username up to 80 characters without @.")
    if len(email) > 120:
        field_error("email", "Email must be 120 characters or less.")
    try:
        validate_email(email, check_deliverability=False)
    except EmailNotValidError:
        field_error("email", "Enter a valid email address.")

    if User.query.filter_by(username=username).first():
        field_error("username", "Username already taken.", 409)
    if User.query.filter_by(email=email).first():
        field_error("email", "Email already registered.", 409)

    password_hash = generate_password_hash(data["password"])
    user = User(username=username, email=email, password_hash=password_hash)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        # simultaneous registrations
        db.session.rollback()
        abort(409, "Username or email already taken.")
    return {"success": True, "message": "Account created."}, 201


@app.post("/api/login")
def login():
    """login with username or email"""
    data = read_form()
    name = data.get("email") or data.get("username")
    password = data.get("password")
    if not isinstance(name, str) or not name.strip():
        field_error("username", "Enter your username or email.")
    if not isinstance(password, str) or not password.strip():
        field_error("password", "Enter your password.")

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
        abort(422, "Provide at least one entry field.")
    for field in data:
        if field not in allowed_fields:
            field_error(field, "Unknown entry field.")

    # keep unchanged values on partial updates
    title = data.get("title", entry.title)
    media_type = data.get("type", entry.type)
    status = data.get("status", entry.status)
    watched = data.get("watched", entry.watched)
    total = data.get("total", entry.total)
    score = data.get("score", entry.score)

    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 200:
        field_error("title", "Enter a title of 1 to 200 characters.")
    if media_type not in ("Movie", "Series", "Anime"):
        field_error("type", "Choose Movie, Series, or Anime.")
    if status not in STATUSES:
        field_error("status", "Choose a valid status.")
    if type(total) is not int or not 1 <= total <= 9999:
        field_error("total", "Enter a whole number from 1 to 9999.")
    if media_type == "Movie" and total != 1:
        field_error("total", "A movie counts as one episode.")
    if type(watched) is not int or not 0 <= watched <= total:
        field_error("watched", "Progress must be a whole number between zero and the total.")
    if score is not None and (type(score) is not int or not 1 <= score <= 10):
        field_error("score", "Leave the score blank or enter a whole number from 1 to 10.")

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
    location = url_for("entry_details", entry_id=entry.id)
    return entry.to_dict(), 201, {"Location": location}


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
