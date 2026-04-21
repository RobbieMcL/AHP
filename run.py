"""Development server entry point."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.models import db

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")
    debug = os.environ.get("FLASK_ENV", "development") == "development"

    print(f"\nMeeting Intelligence running at http://{host}:{port}")
    print("Press Ctrl+C to stop.\n")
    app.run(host=host, port=port, debug=debug)
