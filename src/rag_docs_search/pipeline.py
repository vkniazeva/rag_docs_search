import logging
import time

from rag_docs_search.config import CONTRACTS_DIR, PIPELINE_BATCH_SIZE, PIPELINE_LIMIT
from rag_docs_search.ingestion.chunking import chunk_document
from rag_docs_search.ingestion.readers import read_document_with_timeout
from rag_docs_search.storage.db import save_chunks
from rag_docs_search.storage.embeddings import embed_chunks
from rag_docs_search.storage.pipeline_status import register_files, get_pending_batch, set_status, get_stats, reset_in_progress, PipelineStatus

log = logging.getLogger(__name__)

ALLOWED_DOCS_FORMATS = ['.pdf', '.docx', '.xlsx']
MODEL = "nomic-embed-text"


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")

    # register all files — ON CONFLICT DO NOTHING skips already registered
    all_files = list(CONTRACTS_DIR.glob("**/*"))
    all_files = [f for f in all_files if f.is_file() and f.suffix.lower() in ALLOWED_DOCS_FORMATS]
    log.info(f"Found {len(all_files)} files in corpus")
    register_files(all_files)
    log.info(get_stats())

    reset_in_progress()

    processed_this_run = 0

    while True:
        if PIPELINE_LIMIT and processed_this_run >= PIPELINE_LIMIT:
            log.info(f"Reached limit of {PIPELINE_LIMIT} files for this run")
            break

        batch = get_pending_batch(PIPELINE_BATCH_SIZE)
        if not batch:
            log.info("No pending files left")
            break

        batch_start = time.time()

        for file in batch:
            if PIPELINE_LIMIT and processed_this_run >= PIPELINE_LIMIT:
                break

            file_path = file["file_path"]
            try:
                set_status(file_path, PipelineStatus.IN_PROGRESS)
                doc = read_document_with_timeout(file_path)
                if doc is None:
                    set_status(file_path, PipelineStatus.SCAN_QUEUE)
                    processed_this_run += 1
                    continue
                chunks = chunk_document(doc, file["doc_name"])
                chunks = embed_chunks(chunks, MODEL)
                save_chunks(chunks)
                set_status(file_path, PipelineStatus.DONE)
            except Exception as e:
                if "pipeline" in str(e).lower() or "ocr" in str(e).lower():
                    set_status(file_path, PipelineStatus.SCAN_QUEUE)
                else:
                    set_status(file_path, PipelineStatus.FAILED, error=str(e))
                log.error(f"Failed: {file_path} — {e}")

            processed_this_run += 1

        elapsed = time.time() - batch_start
        log.info(f"Batch done in {elapsed:.1f}s | processed this run: {processed_this_run} | {get_stats()}")
