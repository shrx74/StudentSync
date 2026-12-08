import bcrypt
from flask import Blueprint, jsonify

from models.user import User
from repositories.user_repository import UserRepository
from utils import get_data


user_bp = Blueprint("users", __name__)
repo = UserRepository()

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 72


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def password_matches(password, password_hash):
    if password_hash is None or len(password.encode()) > MAX_PASSWORD_LENGTH:
        return False

    return bcrypt.checkpw(password.encode(), password_hash.encode())


def user_json(user):
    return {
        "user_id": user.user_id,
        "full_name": user.full_name,
        "email": user.email
    }


@user_bp.route("/users", methods=["POST"])
def create_user():
    data = get_data(["full_name", "email"])

    user = repo.create_user(
        data["full_name"], data["email"]
    )

    return jsonify(user_json(user)), 201


@user_bp.route("/users/register", methods=["POST"])
def register():
    data = get_data(["full_name", "email", "password"])
    email = data["email"].strip().lower()

    User(None, data["full_name"], email)

    if not MIN_PASSWORD_LENGTH <= len(data["password"].encode()) <= MAX_PASSWORD_LENGTH:
        raise ValueError("Password must be 8 to 72 characters")

    if repo.find_by_email(email) is not None:
        return jsonify({"error": "Email is already registered"}), 409

    user = repo.create_user(
        data["full_name"].strip(), email,
        hash_password(data["password"])
    )

    return jsonify(user_json(user)), 201


@user_bp.route("/users/login", methods=["POST"])
def login():
    data = get_data(["email", "password"])
    account = repo.find_by_email(data["email"].strip().lower())

    if account is None:
        return jsonify({"error": "Invalid email or password"}), 401

    user, password_hash = account

    if not password_matches(data["password"], password_hash):
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify(user_json(user))


@user_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = repo.find_by_id(user_id)

    if user is None:
        return jsonify({"error": "User not found"}), 404

    return jsonify(user_json(user))
