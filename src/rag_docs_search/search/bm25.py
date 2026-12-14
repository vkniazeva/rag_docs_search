from rag_docs_search.storage.db import get_connection
from psycopg2 import sql
from rag_docs_search.config import DB_TABLE


def search_bm25(query: str, top_k=5) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        sql.SQL("""
                SELECT id, text, source, title, headings, ts_rank(fts_vector, plainto_tsquery('english', %s)) AS score
                FROM {}
                WHERE fts_vector @@ plainto_tsquery('english', %s)
                -- Tried simple config (preserves numbers/identifiers): recall 0.83→0.87, hybrid MRR unchanged vs vector
                ORDER BY score DESC
                LIMIT %s
            """).format(sql.Identifier(DB_TABLE)),
        (query, query, top_k))
    
    rows = cursor.fetchall()
    rows_to_dicts = []
    for row in rows:
        rows_to_dicts.append({
            "id": row[0],
            "text": row[1],
            "source": row[2],
            "title": row[3],
            "headings": row[4],
            "score": float(row[5])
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
    