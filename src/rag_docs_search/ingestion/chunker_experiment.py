from rag_docs_search.ingestion.readers import read_document
from docling_core.transforms.chunker.hierarchical_chunker import HierarchicalChunker
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker

file_path = "/Users/viktoriiakniazeva/projects/rag_docs_search/docs/contracts/example_docs/01_Letter_of_Intent_FSS-FIT-LOI-2026-009.docx"
doc = read_document(file_path)

hier_chuncker = HierarchicalChunker(max_tokens=512, overlap=50)
hybrid_chunker = HybridChunker(max_tokens=512, overlap=50, merge_peers=True)

hierarchical_chunks = hier_chuncker.chunk(doc)
hybrid_chunks = hybrid_chunker.chunk(doc)

hier_list = list(hierarchical_chunks)
hybrid_list = list(hybrid_chunks)

for i, (h, hyb) in enumerate(zip(hier_list, hybrid_list)):
    print(f"\n{'='*60} CHUNK {i} {'='*60}")

    print(f"\n--- HIERARCHICAL (len={len(h.text)}) ---")
    print(f"Headings: {h.meta.headings}")
    print(h.text[:500])

    print(f"\n--- HYBRID (len={len(hyb.text)}) ---")
    print(f"Headings: {hyb.meta.headings}")
    print(hyb.text[:500])

print(f"\n{'='*60}")
print(f"Hierarchical: {len(hier_list)} chunks")
print(f"Hybrid:       {len(hybrid_list)} chunks")    

