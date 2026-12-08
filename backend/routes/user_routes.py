from flask import Blueprint, jsonify

from repositories.user_repository import UserRepository

user_bp = Blueprint("users", __name__)
repo = UserRepository()

# Retrieve user information
@user_bp.get("/users/<int:user_id>")
def get_user(user_id):

    user = repo.find_by_id(user_id)

    if user is None:
        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify({
        "user_id": user.user_id,
        "full_name": user.full_name,
        "email": user.email
    })