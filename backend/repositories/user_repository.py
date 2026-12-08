from database.connection import Database
from models.user import User


class UserRepository:

    def find_by_id(self, user_id):
        with Database.connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT user_id, full_name, email FROM users WHERE user_id = %s",
                    (user_id,)
                )
                row = cursor.fetchone()

        if row is None:
            return None

        return User(row[0], row[1], row[2])

    def find_by_email(self, email):
        with Database.connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT user_id, full_name, email, password_hash
                    FROM users
                    WHERE email = %s
                    """,
                    (email,)
                )
                row = cursor.fetchone()

        if row is None:
            return None

        return User(row[0], row[1], row[2]), row[3]

    def create_user(self, full_name, email, password_hash=None):
        with Database.connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO users (full_name, email, password_hash)
                    VALUES (%s, %s, %s)
                    RETURNING user_id, full_name, email
                    """,
                    (full_name, email, password_hash)
                )
                row = cursor.fetchone()

        return User(row[0], row[1], row[2])
