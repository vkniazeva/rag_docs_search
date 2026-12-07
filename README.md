# Multi-Agent RAG for RFP Automation

An experimental system for processing Requests for Proposals (RFPs). It extracts requirements from RFP documents, finds relevant evidence in a knowledge base of historical contracts, and drafts traceable responses.

The project is built incrementally. The first milestone — document ingestion, chunking, and vector search — is complete. BM25 and hybrid retrieval come next.

## Project goals

- Parse PDF, DOCX, and XLSX documents into structured data.
- Build a searchable knowledge base from historical contracts.
- Retrieve relevant evidence using metadata filters and hybrid search (vector search plus BM25).
- Preserve references from retrieved evidence to its source document.
- Measure retrieval quality before expanding the system with answer generation and agent orchestration.

## Components

1. **Document ingestion** — parse PDF, DOCX, and XLSX files via Docling into a unified structure. Done.
2. **Chunking** — split documents into chunks using `HybridChunker`, preserving section hierarchy and metadata. Done.
3. **Vector storage** — store chunks and embeddings in PostgreSQL with pgvector. Done.
4. **Knowledge retrieval** — combine metadata filtering, vector search, BM25, and later reranking.
5. **RFP processing** — extract and classify requirements into structured data.
6. **Response generation** — draft evidence-based answers, identify gaps, assign confidence, and populate templates.
7. **Multi-agent workflow** — coordinate the parser, retrieval, and response-generation components.

## Technology

- Python 3.13
- Docling — document parsing (PDF, DOCX, XLSX)
- PostgreSQL with pgvector — storage and vector search
- Ollama — local language and embedding models
- FastAPI — service interface (planned)
- LangGraph — orchestration (planned)

## Project structure

```
docs/
  contracts/        source documents (PDF, DOCX, XLSX)
  data/
    chunks/         chunked documents as JSON (one file per source document)
    private/        local-only data, not committed to git
src/
  rag_docs_search/
    config.py       paths and environment settings
    pipeline.py     orchestrates read → chunk → embed → store
    ingestion/
      readers.py    document parsing via Docling
      chunking.py   HybridChunker with metadata extraction
    storage/
      migrate.py    database schema migrations
      embeddings.py embedding generation via Ollama
      db.py         PostgreSQL storage
      search.py     vector similarity search
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install docling
```

Copy `.env.example` to `.env` and fill in the database credentials.

Set `ENV=dev` to save chunks to `docs/data/chunks/` (committed).
Set `ENV=private` to save to `docs/data/private/chunks/` (local only).

## Running

```bash
make db-start      # start PostgreSQL in Docker
make db-migrate    # create tables and indexes
make pipeline      # ingest, chunk, embed, and store
```

## Chunking experiment

Two chunkers from `docling-core` were compared on the Letter of Intent document:

| Chunker | Chunks produced | Behaviour |
|---|---|---|
| `HierarchicalChunker` | 27 | Splits strictly by document hierarchy — one chunk per element |
| `HybridChunker` | 21 | Combines hierarchy with semantic splitting, merges small adjacent chunks |

`HierarchicalChunker` produced more chunks because it treated each paragraph independently, including splitting the document header across three separate chunks with no headings. `HybridChunker` grouped the header into one chunk and kept each legal clause (1.1, 1.2, 1.3 etc.) as a self-contained unit with the full heading path in metadata.

Key observations:
- `HybridChunker` preserves the full heading hierarchy in metadata: `["1. Scope and documents", "1.1 Initial scope"]` — useful for traceability during retrieval.
- `HierarchicalChunker` sometimes lost heading context for chunks at the top of a section.
- `HybridChunker` with `merge_peers=True` merges small sibling chunks, reducing noise without losing boundaries.

`HybridChunker` was selected. Configuration: `max_tokens=512`, `overlap=50`, `merge_peers=True`.

Each chunk stores: `text`, `source` (filename), `title` (first heading in document), `headings` (full path), `chunk_index`.

## Embedding model experiment

Two local embedding models were compared via Ollama on the synthetic contract corpus (8 documents, 116 chunks):

| Model | Dimensions | Best distance | Notes |
|---|---|---|---|
| `nomic-embed-text` | 768 | 0.133 | Selected |
| `mxbai-embed-large` | 1024 | 0.169 | Dropped |

Four query styles were tested against a known clause from the Data Processing Agreement (clause 12, return and deletion):

| Query style | nomic distance | mxbai distance |
|---|---|---|
| Natural language question | 0.279 | 0.356 |
| Keywords | 0.207 | 0.280 |
| Document-style fragment | 0.133 | 0.169 |
| Close paraphrase | 0.196 | 0.267 |

`nomic-embed-text` consistently returned lower distances and handled natural language questions better — mxbai returned an irrelevant chunk on the question-style query. `nomic-embed-text` was selected as the embedding model.

Document-style fragments (text that sounds like it belongs in the contract) produced the best results for both models.

## Cost constraint

The project runs without paid APIs or hosted services. Models run locally via Ollama. Local inference uses the machine's storage and processing capacity.

## Development roadmap

- [x] Set up Python environment and dependencies.
- [x] Create synthetic contract collection (PDF, DOCX, XLSX).
- [x] Implement document ingestion with Docling.
- [x] Implement chunking with HybridChunker and metadata.
- [x] Save chunks as JSON with source traceability.
- [x] Add PostgreSQL storage and vector search with pgvector.
- [x] Generate embeddings with a local model via Ollama.
- [x] Compare embedding models (nomic-embed-text vs mxbai-embed-large).
- [ ] Add BM25 and evaluate hybrid retrieval.
- [ ] Add reranking and compare retrieval results.
- [ ] Parse RFP requirements and generate traceable draft responses.
- [ ] Orchestrate components with LangGraph and expose via FastAPI.
