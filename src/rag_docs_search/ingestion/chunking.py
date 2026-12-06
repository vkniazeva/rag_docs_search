import logging
from pathlib import Path
import json

from docling.datamodel.document import DoclingDocument
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker

from rag_docs_search.ingestion.readers import read_all

log = logging.getLogger(__name__)

MAX_TOKENS = 512
OVERLAP_TOKENS = 50


def _extract_title(doc: DoclingDocument) -> str | None:
    for item, _ in doc.iterate_items():
        if type(item).__name__ == "SectionHeaderItem":
            return item.text
    return None


def chunk_document(doc: DoclingDocument, source: str) -> list[dict]:
    chunker = HybridChunker(max_tokens=MAX_TOKENS, overlap=OVERLAP_TOKENS, merge_peers=True)
    title = _extract_title(doc)
    chunks = []

    for i, chunk in enumerate(chunker.chunk(doc)):
        headings = chunk.meta.headings if chunk.meta.headings else []
        chunks.append({
            "text": chunk.text,
            "source": source,
            "title": title,
            "headings": headings,
            "chunk_index": i,
        })

    log.info(f"  {source}: {len(chunks)} chunks")
    return chunks


def chunk_all(documents: dict[str, DoclingDocument]) -> list[dict]:
    all_chunks = []
    for source, doc in documents.items():
        all_chunks.extend(chunk_document(doc, source))
    log.info(f"Total chunks: {len(all_chunks)}")
    return all_chunks

def save_all_chunks(chunks: list[dict], output_dir: str | Path) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    grouped = {}
    for chunk in chunks:
        source = chunk["source"]
        grouped.setdefault(source, []).append(chunk)
    
    for source, source_chunks in grouped.items():
        output_file = output_dir / f"{Path(source).stem}_{Path(source).suffix[1:]}_chunks.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(source_chunks, f, ensure_ascii=False, indent=2)
        log.info(f"Saved {len(source_chunks)} chunks to {output_file}")    
    

