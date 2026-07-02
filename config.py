import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "ai_interview_coach")

    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "docx", "txt"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
