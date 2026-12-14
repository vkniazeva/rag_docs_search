import psycopg2
import logging
from psycopg2 import sql
from rag_docs_search.config import POSTGRES_URL, DB_TABLE

log = logging.getLogger(__name__)

def get_connection():
    return psycopg2.connect(POSTGRES_URL)

def save_chunks(chunks: list[dict], table: str = DB_TABLE):
    conn = get_connection()
    cursor = conn.cursor()

    log.info(f"Saving {len(chunks)} chunks to {table}...")
    insert = sql.SQL(
        "INSERT INTO {} (source, title, headings, chunk_index, text, embedding) VALUES (%s, %s, %s, %s, %s, %s)"
    ).format(sql.Identifier(table))
    # Tried: populate fts_vector on insert with simple config — recall 0.83→0.87, MRR unchanged
    # insert = sql.SQL(
    #     "INSERT INTO {} (source, title, headings, chunk_index, text, embedding, fts_vector) VALUES (%s, %s, %s, %s, %s, %s, to_tsvector('simple', %s))"
    # ).format(sql.Identifier(table))

    for c in chunks:
        cursor.execute(insert, (c["source"], c["title"], c["headings"], c["chunk_index"], c["text"], str(c["embedding"])))

    conn.commit()
    log.info("Done")
    cursor.close()
    conn.close()