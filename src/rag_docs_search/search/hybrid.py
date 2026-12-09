from rag_docs_search.search.bm25 import search_bm25
from rag_docs_search.search.vector import search_vector
from rag_docs_search.config import EMBEDDING_MODEL

def search_hybrid(query: str, top_k=5):
    bm25_results = search_bm25(query, top_k)
    vector_results = search_vector(query, top_k)
    scores = {}
    chunks = {}
    for rank, result in enumerate(bm25_results, start=1):
        scores[result["id"]] = _rrf(rank)
        chunks[result["id"]] = result

    for rank, result in enumerate(vector_results, start=1):
            scores[result["id"]] = scores.get(result["id"], 0) + _rrf(rank)
            chunks[result["id"]] = result
            
    
    sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [chunks[id] for id, score in sorted_results[:top_k]]

def _rrf(rank: int) -> float:
      return 1 / (rank + 60)