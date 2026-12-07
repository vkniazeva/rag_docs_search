import psycopg2
import logging
from rag_docs_search.config import POSTGRES_URL

log = logging.getLogger(__name__)

def get_connection():
    return psycopg2.connect(POSTGRES_URL)

def save_chunks(chunks: list[dict], table: str = "chunks"):
    conn = get_connection()
    cursor = conn.cursor()

    log.info(f"Saving {len(chunks)} chunks to {table}...")
    values = [
        (c["source"], c["title"], c["headings"], c["chunk_index"], c["text"], str(c["embedding"]))
        for c in chunks
    ]

    cursor.executemany(f"""
        INSERT INTO {table} (source, title, headings, chunk_index, text, embedding)
        VALUES (%s, %s, %s, %s, %s, %s)
        """, values)

    conn.commit()
    log.info("Done")
    cursor.close()
    conn.close()