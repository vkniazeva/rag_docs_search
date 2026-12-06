import logging

from rag_docs_search.config import CONTRACTS_DIR, CHUNKS_DIR
from rag_docs_search.ingestion.chunking import chunk_all, save_all_chunks
from rag_docs_search.ingestion.readers import read_all

log = logging.getLogger(__name__)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    documents = read_all(CONTRACTS_DIR)
    chunks = chunk_all(documents)
    save_all_chunks(chunks, CHUNKS_DIR)