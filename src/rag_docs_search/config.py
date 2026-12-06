import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

_private = os.getenv("ENV") == "private"

CONTRACTS_DIR = ROOT_DIR / "docs/contracts"
CHUNKS_DIR = ROOT_DIR / ("docs/data/private/chunks" if _private else "docs/data/chunks")
