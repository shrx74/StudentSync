import unittest
import uuid

from app import create_app
from database.connection import Database

class TestAuthentication(unittest.TestCase):

    def setUp(self):

        app = create_app()
        app.config["TESTING"] = True
        app.config["SESSION_COOKIE_SECURE"] = False

        self.client = app.test_client()

        self.email = (
            uuid.uuid4().hex + "@example.com"
        )

        self.other_email = (
            uuid.uuid4().hex + "@example.com"
        )

        self.password = "TestPassword123!"

    def tearDown(self):

        with Database.connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM users
                    WHERE email IN (%s, %s)
                    """,
                    (self.email, self.other_email)
                )

    def csrf_headers(self):

        response = self.client.get("/auth/csrf")

        token = response.get_json()["csrf_token"]

        return {"X-CSRF-Token": token}

    def register(self, email=None):

        return self.client.post(
            "/auth/register",
            json={
                "full_name": "Test Student",
                "email": email or self.email,
                "password": self.password
            },
            headers=self.csrf_headers()
        )

    def login(self, password=None):

        return self.client.post(
            "/auth/login",
            json={
                "email": self.email,
                "password": password or self.password
            },
            headers=self.csrf_headers()
        )

    def test_register(self):

        response = self.register()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.get_json()["email"],
            self.email
        )

        self.assertNotIn(
            "password_hash",
            response.get_json()
        )

        self.assertNotIn(
            "password",
            response.get_json()
        )

    def test_duplicate_email(self):

        self.register()

        response = self.register(
            self.email.upper()
        )

        self.assertEqual(response.status_code, 409)

    def test_invalid_password(self):

        response = self.client.post(
            "/auth/register",
            json={
                "full_name": "Test Student",
                "email": self.email,
                "password": "123"
            },
            headers=self.csrf_headers()
        )

        self.assertEqual(response.status_code, 400)

    def test_password_is_hashed(self):

        self.register()

        with Database.connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT password_hash
                    FROM users
                    WHERE email = %s
                    """,
                    (self.email,)
                )

                password_hash = cursor.fetchone()[0]

        self.assertIsNotNone(password_hash)

        self.assertNotEqual(
            password_hash,
            self.password
        )

    def test_login(self):

        self.register()

        response = self.login()

        self.assertEqual(response.status_code, 200)

    def test_wrong_password(self):

        self.register()

        response = self.login("WrongPassword123!")

        self.assertEqual(response.status_code, 401)

    def test_current_user(self):

        self.register()
        self.login()

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["email"],
            self.email
        )

    def test_unauthenticated(self):

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)

    def test_registration_does_not_login(self):

        self.register()

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)

    def test_logout(self):

        self.register()
        self.login()

        response = self.client.post(
            "/auth/logout",
            headers=self.csrf_headers()
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)

    def test_missing_csrf_token(self):

        response = self.client.post(
            "/auth/register",
            json={
                "full_name": "Test Student",
                "email": self.email,
                "password": self.password
            }
        )

        self.assertEqual(response.status_code, 403)

    def test_invalid_csrf_token(self):

        self.csrf_headers()

        response = self.client.post(
            "/auth/register",
            json={
                "full_name": "Test Student",
                "email": self.email,
                "password": self.password
            },
            headers={"X-CSRF-Token": "incorrect"}
        )

        self.assertEqual(response.status_code, 403)

    def test_csrf_rotation(self):

        self.register()

        old_token = self.csrf_headers()

        self.login()

        response = self.client.post(
            "/auth/logout",
            headers=old_token
        )

        self.assertEqual(response.status_code, 403)

    def test_user_isolation(self):

        self.register()

        other = self.register(
            self.other_email
        ).get_json()

        current = self.login().get_json()

        my_id = current["user_id"]
        other_id = other["user_id"]

        response = self.client.get(
            f"/users/{my_id}/dashboard"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            f"/users/{other_id}/dashboard"
        )

        self.assertEqual(response.status_code, 403)

    def test_resource_isolation(self):

        self.register()

        other = self.register(
            self.other_email
        ).get_json()

        current = self.login().get_json()

        my_id = current["user_id"]
        other_id = other["user_id"]

        # Create a semester belonging to another user
        with Database.connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO semesters
                    (user_id, semester_name,
                     start_date, end_date)
                    VALUES (%s, %s, %s, %s)
                    RETURNING semester_id
                    """,
                    (
                        other_id,
                        "Private Semester",
                        "2026-09-01",
                        "2026-12-31"
                    )
                )

                semester_id = cursor.fetchone()[0]

        url = (
            f"/users/{my_id}/semesters/{semester_id}"
        )

        # Cannot read another student's semester
        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

        # Cannot update another student's semester
        response = self.client.put(
            url,
            json={
                "semester_name": "Changed",
                "start_date": "2026-09-01",
                "end_date": "2026-12-31"
            },
            headers=self.csrf_headers()
        )

        self.assertEqual(response.status_code, 404)

        # Cannot delete another student's semester
        response = self.client.delete(
            url,
            headers=self.csrf_headers()
        )

        self.assertEqual(response.status_code, 404)

        # Cannot create a course in their semester
        response = self.client.post(
            f"/users/{my_id}/courses",
            json={
                "semester_id": semester_id,
                "course_code": "CS1234",
                "course_name": "Unauthorized Course"
            },
            headers=self.csrf_headers()
        )

        self.assertEqual(response.status_code, 404)

    def test_old_registration_disabled(self):

        response = self.client.post(
            "/users",
            json={
                "full_name": "Test Student",
                "email": self.email
            },
            headers=self.csrf_headers()
        )

        self.assertIn(response.status_code, (404, 405))

if __name__ == "__main__":
    unittest.main()