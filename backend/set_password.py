from getpass import getpass

from werkzeug.security import generate_password_hash

from repositories.user_repository import UserRepository

def main():

    repo = UserRepository()

    email = input("Enter account email: ").strip().lower()

    password = getpass("Enter new password: ")
    confirm = getpass("Confirm password: ")

    if password != confirm:
        print("Passwords do not match.")
        return

    if len(password) < 12 or len(password) > 128:
        print("Password must contain 12 to 128 characters.")
        return

    password_hash = generate_password_hash(password)

    updated = repo.set_initial_password(
        email,
        password_hash
    )

    if updated:
        print("Password configured successfully.")

    else:
        print(
            "Account not found or password already configured."
        )

if __name__ == "__main__":
    main()