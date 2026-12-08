from unittest.mock import patch

from app import create_app
from models.user import User
from routes.user_routes import hash_password


USER = User(1, "Demo Student", "demo@studentsync.example")


@patch("routes.user_routes.repo")
def test_register(mock_repo):
    mock_repo.find_by_email.return_value = None
    mock_repo.create_user.return_value = USER
    client = create_app().test_client()

    response = client.post("/users/register", json={
        "full_name": "Demo Student",
        "email": "Demo@StudentSync.example",
        "password": "password123"
    })

    assert response.status_code == 201
    assert response.get_json()["user_id"] == 1

    name, email, password_hash = mock_repo.create_user.call_args.args
    assert email == "demo@studentsync.example"
    assert password_hash.startswith("$2b$")


@patch("routes.user_routes.repo")
def test_register_short_password(mock_repo):
    client = create_app().test_client()

    response = client.post("/users/register", json={
        "full_name": "Demo Student",
        "email": "demo@studentsync.example",
        "password": "short"
    })

    assert response.status_code == 400
    mock_repo.create_user.assert_not_called()


@patch("routes.user_routes.repo")
def test_register_invalid_email(mock_repo):
    client = create_app().test_client()

    response = client.post("/users/register", json={
        "full_name": "Demo Student",
        "email": "not-an-email",
        "password": "password123"
    })

    assert response.status_code == 400
    mock_repo.create_user.assert_not_called()


@patch("routes.user_routes.repo")
def test_register_email_taken(mock_repo):
    mock_repo.find_by_email.return_value = (USER, "hash")
    client = create_app().test_client()

    response = client.post("/users/register", json={
        "full_name": "Demo Student",
        "email": "demo@studentsync.example",
        "password": "password123"
    })

    assert response.status_code == 409
    mock_repo.create_user.assert_not_called()


@patch("routes.user_routes.repo")
def test_login(mock_repo):
    mock_repo.find_by_email.return_value = (USER, hash_password("password123"))
    client = create_app().test_client()

    response = client.post("/users/login", json={
        "email": "demo@studentsync.example",
        "password": "password123"
    })

    assert response.status_code == 200
    assert response.get_json()["full_name"] == "Demo Student"


@patch("routes.user_routes.repo")
def test_login_wrong_password(mock_repo):
    mock_repo.find_by_email.return_value = (USER, hash_password("password123"))
    client = create_app().test_client()

    response = client.post("/users/login", json={
        "email": "demo@studentsync.example",
        "password": "wrongpassword"
    })

    assert response.status_code == 401


@patch("routes.user_routes.repo")
def test_login_unknown_email(mock_repo):
    mock_repo.find_by_email.return_value = None
    client = create_app().test_client()

    response = client.post("/users/login", json={
        "email": "nobody@studentsync.example",
        "password": "password123"
    })

    assert response.status_code == 401


@patch("routes.user_routes.repo")
def test_register_long_password(mock_repo):
    client = create_app().test_client()

    response = client.post("/users/register", json={
        "full_name": "Demo Student",
        "email": "demo@studentsync.example",
        "password": "a" * 73
    })

    assert response.status_code == 400
    mock_repo.create_user.assert_not_called()
