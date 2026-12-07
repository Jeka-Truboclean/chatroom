from functools import wraps

from flask import Flask, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

import config
import db

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def error(message, status):
    return jsonify(error=message), status


def json_field(name):
    data = request.get_json(silent=True)
    value = data.get(name) if isinstance(data, dict) else None
    return value if isinstance(value, str) else ""


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            return error("Please log in first.", 401)
        return view(*args, **kwargs)

    return wrapper


@app.errorhandler(db.DatabaseError)
def database_error(_):
    return error("The server could not reach the database.", 500)


@app.errorhandler(404)
def not_found(_):
    return error("Unknown address.", 404)


@app.errorhandler(405)
def wrong_method(_):
    return error("Wrong request method.", 405)


@app.errorhandler(500)
def server_error(_):
    return error("Something went wrong on the server.", 500)


@app.post("/register")
def register():
    username = json_field("username").strip()
    password = json_field("password")
    if not username or not password:
        return error("Username and password are required.", 400)
    if not db.create_user(username, generate_password_hash(password)):
        return error("That username is already taken.", 409)
    return jsonify(message="Account created."), 201


@app.post("/login")
def login():
    username = json_field("username").strip()
    password = json_field("password")
    if not username or not password:
        return error("Username and password are required.", 400)
    user = db.find_user(username)
    valid = user is not None and check_password_hash(
        user["password_hash"], password
    )
    if not valid:
        return error("Wrong username or password.", 401)
    session["username"] = username
    return jsonify(username=username)


@app.post("/logout")
def logout():
    session.clear()
    return jsonify(message="Logged out.")


@app.post("/messages")
@login_required
def send_message():
    content = json_field("content").strip()
    if not content:
        return error("Message cannot be empty.", 400)
    db.add_message(session["username"], content)
    return jsonify(message="Sent."), 201


@app.get("/messages")
@login_required
def get_messages():
    after = request.args.get("after", 0, type=int)
    rows = db.messages_after(after)
    for row in rows:
        row["sent_at"] = row["sent_at"].isoformat(timespec="seconds")
    return jsonify(rows)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.SERVER_PORT)
