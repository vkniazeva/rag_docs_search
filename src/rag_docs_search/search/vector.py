from rag_docs_search.storage.embeddings import get_embedding
from rag_docs_search.storage.db import get_connection


def search_vector(query: str, model: str, top_k=2):
    vector = get_embedding(query, model)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
      SELECT text, source, title, headings, chunk_index,  embedding <=> %s::vector AS distance
      FROM chunks
      ORDER BY distance
      LIMIT %s
  """, (str(vector), top_k))

    results = cursor.fetchall()
    results_to_dicts = []
    for result in results:
        results_to_dicts.append({
            "text": result[0],
            "source": result[1],
            "title": result[2],
            "headings": result[3],
            "chunk_index": result[4],
            "score": float(result[5])
        })
    cursor.close()  
    conn.close()
    return results_to_dicts
