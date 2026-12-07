import logging
import psycopg2
from rag_docs_search.config import POSTGRES_URL

log = logging.getLogger(__name__)

CREATE_EXTENSION = "CREATE EXTENSION IF NOT EXISTS vector;"

CREATE_CHUNKS_TABLE = """
CREATE TABLE IF NOT EXISTS chunks (
    id          SERIAL PRIMARY KEY,
    source      TEXT NOT NULL,
    title       TEXT,
    headings    TEXT[],
    chunk_index INT NOT NULL,
    text        TEXT NOT NULL,
    embedding   VECTOR(768)
);
"""

CREATE_INDEX = """
CREATE INDEX IF NOT EXISTS chunks_embedding_idx
ON chunks USING hnsw (embedding vector_cosine_ops);
"""

CREATE_CHUNKS_MXBAI_TABLE = """
CREATE TABLE IF NOT EXISTS chunks_mxbai (
    id          SERIAL PRIMARY KEY,
    source      TEXT NOT NULL,
    title       TEXT,
    headings    TEXT[],
    chunk_index INT NOT NULL,
    text        TEXT NOT NULL,
    embedding   VECTOR(1024)
);
"""

CREATE_INDEX_MXBAI = """
CREATE INDEX IF NOT EXISTS chunks_mxbai_embedding_idx
ON chunks_mxbai USING hnsw (embedding vector_cosine_ops);
"""


def run():
    conn = psycopg2.connect(POSTGRES_URL)
    try:
        with conn:
            with conn.cursor() as cur:
                log.info("Creating vector extension...")
                cur.execute(CREATE_EXTENSION)
                log.info("Creating chunks table (nomic)...")
                cur.execute(CREATE_CHUNKS_TABLE)
                cur.execute(CREATE_INDEX)
                log.info("Creating chunks_mxbai table...")
                cur.execute(CREATE_CHUNKS_MXBAI_TABLE)
                cur.execute(CREATE_INDEX_MXBAI)
        log.info("Migration complete.")
    finally:
        conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    run()
