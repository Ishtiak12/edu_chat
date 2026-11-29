"""Single source of truth for the personalized learning Q&A chatbot."""
import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://diu:diu@localhost:5433/personalized_learning",
)

# Embeddings: BGE-M3 produces 1024-dimensional multilingual vectors.
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
MODEL_NAME_TAG = os.getenv("MODEL_NAME_TAG", "bge-m3@1024")
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "1024"))
EMBEDDING_SERVICE_URL = os.getenv("EMBEDDING_SERVICE_URL", "http://127.0.0.1:8001")
EMBEDDING_DEVICE = os.getenv("EMBEDDING_DEVICE", "auto")

# Chunking (token counts should use the BGE-M3 tokenizer).
CHUNK_TARGET_TOKENS = int(os.getenv("CHUNK_TARGET_TOKENS", "300"))
CHUNK_OVERLAP_TOKENS = int(os.getenv("CHUNK_OVERLAP_TOKENS", "60"))
CHUNK_MAX_TOKENS = int(os.getenv("CHUNK_MAX_TOKENS", "512"))

# Retrieval
RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", "15"))
RRF_K = int(os.getenv("RRF_K", "60"))
GENERATION_TOP_K = int(os.getenv("GENERATION_TOP_K", "5"))

# Qwen3 through Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:30b-a3b-instruct-2507-q4_K_M")
OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "32768"))
OLLAMA_TEMPERATURE = float(os.getenv("OLLAMA_TEMPERATURE", "0"))
OLLAMA_DISABLE_THINKING = os.getenv("OLLAMA_DISABLE_THINKING", "0").lower() in ("1", "true", "yes")
OLLAMA_REPEAT_PENALTY = float(os.getenv("OLLAMA_REPEAT_PENALTY", "1.15"))
OLLAMA_NUM_PREDICT = int(os.getenv("OLLAMA_NUM_PREDICT", "1500"))
MAX_HISTORY_TURNS = int(os.getenv("MAX_HISTORY_TURNS", "10"))

# Content and runtime logs
DATA_DIR = os.getenv("DATA_DIR", "data")
CHAT_LOG_DIR = os.getenv("CHAT_LOG_DIR", "logs/chats")

# Optional development access keys; configure authentication before production.
DEV_KEY = os.getenv("DEV_KEY") or None
