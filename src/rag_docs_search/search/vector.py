from rag_docs_search.storage.embeddings import get_embedding
from rag_docs_search.storage.db import get_connection
from rag_docs_search.config import EMBEDDING_MODEL
from psycopg2 import sql
from rag_docs_search.config import DB_TABLE


def search_vector(query: str, top_k=2):
    vector = get_embedding(query, EMBEDDING_MODEL)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
      sql.SQL("""
          SELECT id, text, source, title, headings, chunk_index, embedding <=> %s::vector AS distance
          FROM {}
          ORDER BY distance
          LIMIT %s
      """).format(sql.Identifier(DB_TABLE)),
      (str(vector), top_k)
  )

    results = cursor.fetchall()
    results_to_dicts = []
    for result in results:
        results_to_dicts.append({
            "id": result[0],
            "text": result[1],
            "source": result[2],
            "title": result[3],
            "headings": result[4],
            "chunk_index": result[5],
            "score": float(result[6])
        })
    cursor.close()  
    conn.close()
    return results_to_dicts
