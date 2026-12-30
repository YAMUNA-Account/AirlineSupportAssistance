
import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from project root
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE)


# Application settings
APP_NAME = "AirlineSupportAssistance"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "false").lower() == "true"


# Backend settings
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))


# Authentication settings
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)


# AI settings
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


# RAG settings
DOCUMENTS_PATH = PROJECT_ROOT / "data" / "documents"
VECTORSTORE_PATH = PROJECT_ROOT / "data" / "vectorstore"
