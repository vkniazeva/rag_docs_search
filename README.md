# Multi-Agent RAG for RFP Automation

An experimental system for processing Requests for Proposals (RFPs). It extracts requirements from RFP documents, finds relevant evidence in a knowledge base of historical contracts, and drafts traceable responses.

The project is built incrementally. Document ingestion, chunking, vector search, BM25, and hybrid retrieval are complete. Currently ingesting a real contract corpus (~1677 documents).

## Project goals

- Parse PDF, DOCX, and XLSX documents into structured data.
- Build a searchable knowledge base from historical contracts.
- Retrieve relevant evidence using hybrid search (vector search + BM25 via RRF).
- Preserve references from retrieved evidence to its source document.
- Measure retrieval quality before expanding the system with answer generation and agent orchestration.

## Components

1. **Document ingestion** — parse PDF, DOCX, and XLSX files via Docling into a unified structure. Done.
2. **Chunking** — split documents into chunks using `HybridChunker`, preserving section hierarchy and metadata. Done.
3. **Vector storage** — store chunks and embeddings in PostgreSQL with pgvector. Done.
4. **Knowledge retrieval** — vector search, BM25, hybrid search via RRF. Done on synthetic corpus.
5. **RFP processing** — extract and classify requirements into structured data. Planned.
6. **Response generation** — draft evidence-based answers, identify gaps, assign confidence. Planned.
7. **Multi-agent workflow** — coordinate the parser, retrieval, and response-generation components. Planned.

## Technology

- Python 3.13
- Docling — document parsing (PDF, DOCX, XLSX)
- PostgreSQL with pgvector — storage, vector search, and BM25 (tsvector)
- Ollama — local embedding model (`nomic-embed-text`)
- LibreOffice — DOCX conversion for complex documents with DrawingML
- FastAPI — service interface (planned)
- LangGraph — orchestration (planned)

## Project structure

```
docs/
  contracts/
    example_docs/   synthetic corpus (8 documents, committed)
    private/        real corpus (~1677 documents, local only)
  data/
    chunks/         chunked synthetic documents as JSON
    private/        local-only data, not committed to git
src/
  rag_docs_search/
    config.py           paths, environment settings, pipeline config
    pipeline.py         batch orchestration: read → chunk → embed → store
    ingestion/
      readers.py        document parsing via Docling, timeout support
      chunking.py       HybridChunker with metadata extraction
    storage/
      migrate.py        database schema migrations
      embeddings.py     embedding generation via Ollama
      db.py             PostgreSQL storage
      pipeline_state.py pipeline_status table — batch state tracking
    search/
      vector.py         vector similarity search
      bm25.py           BM25 via PostgreSQL FTS (tsvector, ts_rank)
      hybrid.py         hybrid search via RRF
      experiments/
        search_type_evaluation.py   evaluation script (Recall, Precision, MRR, nDCG)
        rag_retrieval_evaluation_dataset.csv   ground truth for synthetic corpus
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install docling
brew install --cask libreoffice  # for DOCX with DrawingML
```

Copy `.env.example` to `.env` and fill in the database credentials.

```
ENV=private          # use real corpus in docs/contracts/private/
PIPELINE_LIMIT=100   # process first N files (0 = no limit)
PIPELINE_BATCH_SIZE=10
PARSE_TIMEOUT=20     # seconds before a document is moved to scan_queue
```

## Running

```bash
make db-start           # start PostgreSQL in Docker
make db-migrate         # create tables and indexes
make pipeline           # ingest synthetic corpus
make private-pipeline   # ingest real corpus (ENV=private)
```

## Chunking experiment

Two chunkers from `docling-core` were compared on the Letter of Intent document:

| Chunker | Chunks produced | Behaviour |
|---|---|---|
| `HierarchicalChunker` | 27 | Splits strictly by document hierarchy — one chunk per element |
| `HybridChunker` | 21 | Combines hierarchy with semantic splitting, merges small adjacent chunks |

`HybridChunker` was selected. Configuration: `max_tokens=512`, `overlap=50`, `merge_peers=True`.

Each chunk stores: `text`, `source` (filename), `title` (first heading in document), `headings` (full path), `chunk_index`.

## Embedding model experiment

Two local embedding models were compared via Ollama on the synthetic corpus (8 documents, 116 chunks):

| Model | Dimensions | Best distance | Notes |
|---|---|---|---|
| `nomic-embed-text` | 768 | 0.133 | Selected |
| `mxbai-embed-large` | 1024 | 0.169 | Dropped |

`nomic-embed-text` was selected. Document-style fragments (text that sounds like it belongs in the contract) produced the best results for both models.

## Retrieval evaluation (synthetic corpus)

Evaluation on 10 semantic questions + 3 keyword queries, top-k=10:

| Method | Recall | Precision | MRR | nDCG |
|---|---|---|---|---|
| Vector | 0.88 | 0.21 | 0.72 | 0.78 |
| Hybrid (RRF) | 0.88 | 0.21 | 0.72 | 0.78 |

Hybrid showed no improvement on the synthetic corpus — small size and semantic queries mean vector already finds correct chunks, BM25 confirms the same results. Improvement expected on real corpus with exact identifiers and document numbers.

Known limitation: exact document number search (e.g. `FSS-FIT-LOI-2026-009`) works poorly — tsvector splits identifiers into tokens, vector treats them as noise.

## Batch pipeline

The pipeline uses a `pipeline_status` table in PostgreSQL to track processing state per document:

- `pending` — not yet processed
- `in_progress` — currently being processed
- `done` — successfully chunked, embedded, and stored
- `scan_queue` — timed out during parsing (likely scanned PDF or complex DOCX)
- `failed` — error during processing

Documents that exceed `PARSE_TIMEOUT` are moved to `scan_queue` and skipped. The pipeline can be restarted safely — already processed documents are skipped.

## Cost constraint

The project runs without paid APIs or hosted services. Models run locally via Ollama.

## Development roadmap

- [x] Set up Python environment and dependencies.
- [x] Create synthetic contract collection (PDF, DOCX, XLSX).
- [x] Implement document ingestion with Docling.
- [x] Implement chunking with HybridChunker and metadata.
- [x] Save chunks as JSON with source traceability.
- [x] Add PostgreSQL storage and vector search with pgvector.
- [x] Generate embeddings with a local model via Ollama.
- [x] Compare embedding models (nomic-embed-text vs mxbai-embed-large).
- [x] Add BM25 via PostgreSQL FTS.
- [x] Implement hybrid search via RRF.
- [x] Evaluate retrieval quality on synthetic corpus.
- [x] Build batch pipeline with state tracking for real corpus ingestion.
- [ ] Finish ingesting real corpus and evaluate hybrid vs vector.
- [ ] Add reranking and compare retrieval results.
- [ ] Parse RFP requirements and generate traceable draft responses.
- [ ] Orchestrate components with LangGraph and expose via FastAPI.
