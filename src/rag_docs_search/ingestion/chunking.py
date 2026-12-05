import logging
from pathlib import Path
from docling.datamodel.document import DoclingDocument
from docling_core.transforms.chunker.hierarchical_chunker import HierarchicalChunker

from rag_docs_search.ingestion.readers import read_all, contracts_dir

log = logging.getLogger(__name__)

MAX_TOKENS = 512
OVERLAP_TOKENS = 50


def _extract_title(doc: DoclingDocument) -> str | None:
    if doc.description and doc.description.title:
        return doc.description.title
    for item, _ in doc.iterate_items():
        if type(item).__name__ == "SectionHeaderItem":
            return item.text
    return None


def chunk_document(doc: DoclingDocument, source: str) -> list[dict]:
    chunker = HierarchicalChunker(max_tokens=MAX_TOKENS, overlap=OVERLAP_TOKENS)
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


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    documents = read_all(contracts_dir)
    chunks = chunk_all(documents)

    # preview first 3 chunks
    for chunk in chunks[:3]:
        print(f"\n--- {chunk['source']} | chunk {chunk['chunk_index']} ---")
        print(f"Headings: {chunk['headings']}")
        print(chunk['text'][:300])
