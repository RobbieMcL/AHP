"""Initialize the database (create all tables). Safe to run multiple times."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.models import db


def main():
    app = create_app()
    with app.app_context():
        db.create_all()
        print(f"✓ Database initialized at: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print("  Run `python seed_data.py` to add sample data.")
        print("  Run `python run.py` to start the server.")


if __name__ == "__main__":
    main()
