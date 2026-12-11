"""All settings in one place. Tune these first if answers are not good."""
import os

# ---- Paths ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
DB_PATH = os.path.join(DATA_DIR, "feedback.db")

# ---- Models ----
# Any model you have pulled in Ollama (check with: ollama list)
LLM_MODEL = "llama3.2:latest"
EMBED_MODEL = "nomic-embed-text:latest"   # pull once with: ollama pull nomic-embed-text

# ---- Chunking ----
CHUNK_SIZE = 700       # characters per chunk
CHUNK_OVERLAP = 100    # characters shared between neighbouring chunks

# ---- Retrieval ----
TOP_K = 4                    # how many chunks are sent to the LLM
SIMILARITY_THRESHOLD = 0.50  # below this score -> "not found". Starting guess, TUNE THIS (see README)

# ---- LLM ----
TEMPERATURE = 0.1
NUM_CTX = 4096         # context window; bigger uses more VRAM
HISTORY_TURNS = 3      # how many previous Q&A pairs are remembered

NOT_FOUND_MESSAGE = "This information is not available in the uploaded document."
