import os

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_DIR = os.path.join(BASE_DIR, "db")

# Model configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
GENERATION_MODEL = "gemini-2.5-flash"
COLLECTION_NAME = "document_knowledge_base"

# Chunking Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200