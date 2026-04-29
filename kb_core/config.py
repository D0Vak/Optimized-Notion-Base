"""Configuration for Personal Knowledge Base"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = Path(os.getenv("KB_DATA_DIR", str(PROJECT_ROOT / "data")))
DB_PATH = DATA_DIR / "knowledge_base.db"

# API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Database — PostgreSQL on Railway (DATABASE_URL set), SQLite locally
DATABASE_URL = os.getenv("DATABASE_URL")

# Embedding Configuration
EMBEDDING_MODEL = "models/gemini-embedding-001"
EMBEDDING_DIMENSION = 768

# Search Configuration
SEARCH_TOP_K = 5  # Number of top results to return
SIMILARITY_THRESHOLD = 0.3

# Gemini Configuration
TEXT_MODEL = "models/gemini-2.5-flash"
TEMPERATURE = 0.7

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True, parents=True)
