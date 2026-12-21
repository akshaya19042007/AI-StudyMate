import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "AI StudyMate"

APP_DESCRIPTION = (
    "AI-powered Document Q&A and Learning Companion"
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

EMBEDDING_MODEL = "all-MiniLM-L6-v2"

VECTOR_DATABASE = "ChromaDB"

DATABASE_NAME = "study_progress.db"

CHUNK_SIZE = 500

TOP_K_RESULTS = 3

SUPPORTED_FILE_TYPES = ["pdf"]
