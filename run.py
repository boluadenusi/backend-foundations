from app import create_app
from dotenv import load_dotenv
import os

load_dotenv()

app = create_app()

db_url = os.getenv("DATABASE_URL")

if __name__ == "__main__":
    app.run(debug=True)