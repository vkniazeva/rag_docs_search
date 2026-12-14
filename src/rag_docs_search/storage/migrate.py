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

# add BM25 column to chunks table
ALTER_CHUNK_FTS_VECTOR = """
    ALTER TABLE chunks ADD COLUMN IF NOT EXISTS fts_vector TSVECTOR;
    """

# update table to populate fts_vector column with text data
UPDATE_CHUNK_FTS_VECTOR = """
    UPDATE chunks SET fts_vector = to_tsvector('english', text);
    """
    # Tried simple config: UPDATE chunks SET fts_vector = to_tsvector('simple', text)

# create index on fts_vector column
CREATE_CHUNK_FTS_INDEX = """
    CREATE INDEX IF NOT EXISTS chunks_fts_idx ON chunks USING GIN (fts_vector);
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

CREATE_PIPELINE_TABLE = """ 
    CREATE TABLE IF NOT EXISTS pipeline_status (
        id SERIAL PRIMARY KEY,
        file_path TEXT NOT NULL UNIQUE,
        doc_name TEXT NOT NULL,
        status TEXT NOT NULL, -- e.g., 'pending', 'in_progress', 'completed', 'failed',
        error TEXT,
        updated_at TIMESTAMP DEFAULT now()
        );"""

CREATE_PIPELINE_INDEX = """ 
    CREATE INDEX IF NOT EXISTS pipeline_status_status_idx ON pipeline_status (status);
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
                cur.execute(CREATE_PIPELINE_TABLE)
                cur.execute(CREATE_PIPELINE_INDEX)
                cur.execute(ALTER_CHUNK_FTS_VECTOR)
                cur.execute(UPDATE_CHUNK_FTS_VECTOR)
                cur.execute(CREATE_CHUNK_FTS_INDEX)
                log.info("Creating chunks_mxbai table...")
                cur.execute(CREATE_CHUNKS_MXBAI_TABLE)
                cur.execute(CREATE_INDEX_MXBAI)
        log.info("Migration complete.")
    finally:
        conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    run()
