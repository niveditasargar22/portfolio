from getpass import getpass

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

from models.portfolio_model import initialize_database, upsert_admin_user

load_dotenv()


def main():
    username = input("Admin username: ").strip()
    if not username:
        raise SystemExit("Username cannot be empty.")

    password = getpass("Admin password: ")
    confirmation = getpass("Confirm password: ")
    if not password:
        raise SystemExit("Password cannot be empty.")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")

    initialize_database()
    upsert_admin_user(username, generate_password_hash(password))
    print("Admin account saved.")


if __name__ == "__main__":
    main()
