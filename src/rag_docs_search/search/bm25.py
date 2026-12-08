from rag_docs_search.storage.db import get_connection


def search_bm25(query: str, top_k=5) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT text, source, title, headings, ts_rank(fts_vector, plainto_tsquery('english', %s)) AS score
        FROM chunks
        WHERE fts_vector @@ plainto_tsquery('english', %s)  
        ORDER BY score DESC
        LIMIT %s;
    """,(query, query, top_k))
    
    rows = cursor.fetchall()
    rows_to_dicts = []
    for row in rows:
        rows_to_dicts.append({
            "text": row[0],
            "source": row[1],
            "title": row[2],
            "headings": row[3],
            "score": float(row[4])
        })
    cursor.close()
    conn.close()
    return rows_to_dicts    
    
    
# if __name__ == "__main__":
#     results = search_bm25("payment terms")
#     for r in results:
#         print(r["score"], r["source"])
#         print(r["text"][:100])
#         print()
    