import requests
import json
import logging

from rag_docs_search.config import CHUNKS_DIR

log = logging.getLogger(__name__)
OLLAMA_URL = "http://localhost:11434/api/embed"

def _load_chunks() -> list[dict]:
    all_chunks = []
    
    for file in CHUNKS_DIR.glob("*.json"):
        with open(file, encoding="utf-8") as f:
            chunks = json.load(f)
            all_chunks.extend(chunks)
    return all_chunks

def get_embedding(text: str, model: str) -> list[float]:
    request_data = {
        "model": model,
        "input": text
    }
    
    response = requests.post(OLLAMA_URL, json=request_data)
    return response.json()["embeddings"][0]

def embed_chunks(model: str) -> list[dict]:
    
    all_chunks = _load_chunks()
    
    for i, chunk in enumerate(all_chunks, 1):
        chunk["embedding"] = get_embedding(chunk["text"], model)
        log.info(f"[{i}/{len(all_chunks)}] {chunk['source']} chunk{chunk['chunk_index']}")
    return all_chunks    