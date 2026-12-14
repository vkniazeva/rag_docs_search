import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(ROOT_DIR / ".env", override=True)

_private = os.getenv("ENV") == "private"

CONTRACTS_DIR = ROOT_DIR / ("docs/contracts/private" if _private else "docs/contracts/example_docs")
CHUNKS_DIR = ROOT_DIR / ("docs/data/private/chunks" if _private else "docs/data/chunks")
DB_TABLE = "chunks" if _private else "chunks_experiment"

PIPELINE_LIMIT = int(os.getenv("PIPELINE_LIMIT", 150))
PIPELINE_BATCH_SIZE = int(os.getenv("PIPELINE_BATCH_SIZE", 10))
PARSE_TIMEOUT = int(os.getenv("PARSE_TIMEOUT", 45))



POSTGRES_URL = (
    f"postgresql://{os.getenv('POSTGRES_USER')}:"
    f"{os.getenv('POSTGRES_PASSWORD')}@"
    f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
    f"{os.getenv('POSTGRES_PORT', '5432')}/"
    f"{os.getenv('POSTGRES_DB')}"
)

EMBEDDING_MODEL = "nomic-embed-text"
