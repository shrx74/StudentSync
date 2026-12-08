import secrets

from flask import request, session, jsonify

from database.connection import Database
from repositories.user_repository import UserRepository

repo = UserRepository()

# Routes that do not require login
PUBLIC_ENDPOINTS = {
    "home",
    "auth.csrf_token",
    "auth.register",
    "auth.login"
}

WRITE_METHODS = {
    "POST", "PUT", "PATCH", "DELETE"
}

# Ownership queries for resources with their own IDs
OWNERSHIP_QUERIES = {

    "semester_id": """
        SELECT 1 FROM semesters
        WHERE semester_id = %s AND user_id = %s
    """,

    "course_id": """
        SELECT 1 FROM courses c
        JOIN semesters s
        ON c.semester_id = s.semester_id
        WHERE c.course_id = %s AND s.user_id = %s
    """,

    "task_id": """
        SELECT 1 FROM academic_tasks
        WHERE task_id = %s AND user_id = %s
    """,

    "meeting_id": """
        SELECT 1 FROM class_meetings m
        JOIN courses c ON m.course_id = c.course_id
        JOIN semesters s
        ON c.semester_id = s.semester_id
        WHERE m.meeting_id = %s AND s.user_id = %s
    """,

    "job_id": """
        SELECT 1 FROM jobs
        WHERE job_id = %s AND user_id = %s
    """,

    "shift_id": """
        SELECT 1 FROM work_shifts w
        JOIN jobs j ON w.job_id = j.job_id
        WHERE w.shift_id = %s AND j.user_id = %s
    """,

    "session_id": """
        SELECT 1 FROM study_sessions
        WHERE session_id = %s AND user_id = %s
    """,

    "activity_id": """
        SELECT 1 FROM activities
        WHERE activity_id = %s AND user_id = %s
    """,

    "income_id": """
        SELECT 1 FROM income_records
        WHERE income_id = %s AND user_id = %s
    """,

    "category_id": """
        SELECT 1 FROM expense_categories
        WHERE category_id = %s AND user_id = %s
    """,

    "expense_id": """
        SELECT 1 FROM expense_records
        WHERE expense_id = %s AND user_id = %s
    """,

    "budget_id": """
        SELECT 1 FROM budgets
        WHERE budget_id = %s AND user_id = %s
    """,

    "target_id": """
        SELECT 1 FROM savings_targets
        WHERE target_id = %s AND user_id = %s
    """,

    "contribution_id": """
        SELECT 1 FROM savings_contributions c
        JOIN savings_targets t
        ON c.target_id = t.target_id
        WHERE c.contribution_id = %s
        AND t.user_id = %s
    """,

    "reminder_id": """
        SELECT 1 FROM reminders
        WHERE reminder_id = %s AND user_id = %s
    """
}

# Check CSRF token
def valid_csrf():

    expected = session.get("csrf_token")
    received = request.headers.get("X-CSRF-Token")

    if not expected or not received:
        return False

    if not received.isascii():
        return False

    return secrets.compare_digest(expected, received)

# Check ownership of an individual resource
def owns_resource(field, resource_id, user_id):

    query = OWNERSHIP_QUERIES[field]

    with Database.connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                query,
                (resource_id, user_id)
            )

            return cursor.fetchone() is not None

# Check resource IDs from URL or request body
def check_resource_ids(data, user_id):

    for field in OWNERSHIP_QUERIES:

        resource_id = data.get(field)

        if resource_id is None:
            continue

        if (
            type(resource_id) is not int
            or resource_id <= 0
            or resource_id > 2147483647
        ):
            return jsonify({
                "error": "Invalid " + field
            }), 400

        if not owns_resource(
            field, resource_id, user_id
        ):
            return jsonify({
                "error": "Resource not found"
            }), 404

    return None

# Main security function
def protect_request():

    # Let Flask handle nonexistent routes
    if request.endpoint is None:
        return None

    is_public = request.endpoint in PUBLIC_ENDPOINTS

    # Protect all non-public endpoints
    if not is_public:

        user_id = session.get("user_id")

        if user_id is None:
            return jsonify({
                "error": "Login required"
            }), 401

        if repo.find_by_id(user_id) is None:
            session.clear()

            return jsonify({
                "error": "Login required"
            }), 401

    # Protect all write requests, including login
    if request.method in WRITE_METHODS:

        if not valid_csrf():
            return jsonify({
                "error": "Invalid CSRF token"
            }), 403

    # Public endpoints need no ownership check
    if is_public:
        return None

    # Authentication endpoints do not use URL IDs
    if request.endpoint in {
        "auth.current_user",
        "auth.logout"
    }:
        return None

    user_id = session["user_id"]
    arguments = request.view_args or {}

    # Compare URL user ID against logged-in user
    requested_user = arguments.get("user_id")

    if requested_user != user_id:
        return jsonify({
            "error": "Access denied"
        }), 403

    # Check resource IDs in the URL
    result = check_resource_ids(arguments, user_id)

    if result is not None:
        return result

    # Check resource IDs submitted in JSON
    if request.method in WRITE_METHODS:

        data = request.get_json(silent=True)

        if isinstance(data, dict):

            if "user_id" in data:
                if (
                    type(data["user_id"]) is not int
                    or data["user_id"] != user_id
                ):
                    return jsonify({
                        "error": "Access denied"
                    }), 403

            result = check_resource_ids(data, user_id)

            if result is not None:
                return result

    return None