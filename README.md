# Multi-Agent RAG for RFP Automation

An experimental system for processing Requests for Proposals (RFPs). It extracts requirements from RFP documents, finds relevant evidence in a knowledge base of historical contracts, and drafts traceable responses.

The project is built incrementally. The first milestone — document ingestion and chunking — is complete. Vector storage and retrieval come next.

## Project goals

- Parse PDF, DOCX, and XLSX documents into structured data.
- Build a searchable knowledge base from historical contracts.
- Retrieve relevant evidence using metadata filters and hybrid search (vector search plus BM25).
- Preserve references from retrieved evidence to its source document.
- Measure retrieval quality before expanding the system with answer generation and agent orchestration.

## Components

1. **Document ingestion** — parse PDF, DOCX, and XLSX files via Docling into a unified structure. Done.
2. **Chunking** — split documents into chunks using `HybridChunker`, preserving section hierarchy and metadata. Done.
3. **Knowledge retrieval** — combine metadata filtering, vector search, BM25, and later reranking.
4. **RFP processing** — extract and classify requirements into structured data.
5. **Response generation** — draft evidence-based answers, identify gaps, assign confidence, and populate templates.
6. **Multi-agent workflow** — coordinate the parser, retrieval, and response-generation components.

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
    ingestion/
      readers.py    document parsing via Docling
      chunking.py   HybridChunker with metadata extraction
      pipeline.py   orchestrates read → chunk → save
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install docling
```

Set `ENV=dev` in `.env` to save chunks to `docs/data/chunks/` (committed).
Set `ENV=private` to save to `docs/data/private/chunks/` (local only).

## Running ingestion

```bash
python src/rag_docs_search/ingestion/pipeline.py
```

Reads all documents from `docs/contracts/`, chunks them, and saves JSON to `docs/data/chunks/`.

## Cost constraint

The project runs without paid APIs or hosted services. Models run locally via Ollama. Local inference uses the machine's storage and processing capacity.

## Development roadmap

- [x] Set up Python environment and dependencies.
- [x] Create synthetic contract collection (PDF, DOCX, XLSX).
- [x] Implement document ingestion with Docling.
- [x] Implement chunking with HybridChunker and metadata.
- [x] Save chunks as JSON with source traceability.
- [ ] Add PostgreSQL storage and vector search with pgvector.
- [ ] Generate embeddings with a local model via Ollama.
- [ ] Add BM25 and evaluate hybrid retrieval.
- [ ] Add reranking and compare retrieval results.
- [ ] Parse RFP requirements and generate traceable draft responses.
- [ ] Orchestrate components with LangGraph and expose via FastAPI.
