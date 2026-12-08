import re
import secrets

from flask import Blueprint, request, jsonify, session
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from psycopg.errors import UniqueViolation

from repositories.user_repository import UserRepository

auth_bp = Blueprint("auth", __name__)
repo = UserRepository()

# Return public user information
def user_json(user):
    return {
        "user_id": user.user_id,
        "full_name": user.full_name,
        "email": user.email
    }

# Validate JSON input
def get_auth_data():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("JSON data required")

    return data

# Validate and normalize email
def validate_email(email):
    if not isinstance(email, str):
        raise ValueError("Invalid email")

    email = email.strip().lower()

    if len(email) > 255 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        raise ValueError("Invalid email")

    return email

# Validate password
def validate_password(password):
    if not isinstance(password, str):
        raise ValueError("Invalid password")

    if len(password) < 12 or len(password) > 128:
        raise ValueError(
            "Password must contain 12 to 128 characters"
        )

# Generate or retrieve CSRF token
@auth_bp.get("/auth/csrf")
def csrf_token():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return jsonify({
        "csrf_token": session["csrf_token"]
    })

# Register new account
@auth_bp.post("/auth/register")
def register():

    data = get_auth_data()

    full_name = data.get("full_name")
    email = validate_email(data.get("email"))
    password = data.get("password")

    if not isinstance(full_name, str):
        raise ValueError("Invalid full name")

    full_name = full_name.strip()

    if not full_name or len(full_name) > 100:
        raise ValueError("Invalid full name")

    validate_password(password)

    password_hash = generate_password_hash(password)

    try:
        user = repo.create_user(
            full_name,
            email,
            password_hash
        )

    except UniqueViolation:
        return jsonify({
            "error": "Email already registered"
        }), 409

    return jsonify(user_json(user)), 201

# Login using email and password
@auth_bp.post("/auth/login")
def login():

    data = get_auth_data()

    email = validate_email(data.get("email"))
    password = data.get("password")

    if not isinstance(password, str):
        raise ValueError("Invalid password")

    if not password or len(password) > 128:
        raise ValueError("Invalid password")

    account = repo.find_by_email(email)

    if (
        account is None
        or account["password_hash"] is None
        or not check_password_hash(
            account["password_hash"], password
        )
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    user = account["user"]

    # Remove the old session
    session.clear()

    # Establish the authenticated session
    session["user_id"] = user.user_id
    session["csrf_token"] = secrets.token_hex(32)
    session.permanent = True

    return jsonify(user_json(user))

# Retrieve currently logged-in user
@auth_bp.get("/auth/me")
def current_user():

    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "error": "Login required"
        }), 401

    user = repo.find_by_id(user_id)

    if user is None:
        session.clear()

        return jsonify({
            "error": "Login required"
        }), 401

    return jsonify(user_json(user))

# Logout and clear session
@auth_bp.post("/auth/logout")
def logout():

    session.clear()

    return jsonify({
        "message": "Logged out"
    })