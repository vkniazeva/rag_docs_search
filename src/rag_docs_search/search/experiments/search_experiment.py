

from rag_docs_search.storage.embeddings import get_embedding
from rag_docs_search.storage.db import get_connection


def search(query: str, model: str, table, top_k=2):
    vector = get_embedding(query, model)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(f"""
      SELECT source, title, headings, chunk_index, text, embedding <=> %s::vector AS distance
      FROM {table}
      ORDER BY distance
      LIMIT %s
  """, (str(vector), top_k))

    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results


if __name__ == "__main__":
    query = "export Customer Data commonly used format delete remaining copies termination"
    
    # 1 "in case of termination what are the actions of Processor?"
    # 2 "Processor termination data export deletion Customer Data"
    # 3 "export Customer Data commonly used format delete remaining copies termination"

    print("\n=== nomic-embed-text ===")
    for r in search(query, "nomic-embed-text", "chunks"):
        source, title, headings, chunk_index, text, distance = r
        print(f"\n[{distance:.3f}] {source} | {headings}")
        print(text[:300])

    print("\n=== mxbai-embed-large ===")
    for r in search(query, "mxbai-embed-large", "chunks_mxbai"):
        source, title, headings, chunk_index, text, distance = r
        print(f"\n[{distance:.3f}] {source} | {headings}")
        print(text[:300])