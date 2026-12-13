import logging
import time

from rag_docs_search.config import CONTRACTS_DIR, PIPELINE_BATCH_SIZE, PIPELINE_LIMIT
from rag_docs_search.ingestion.chunking import chunk_document
from rag_docs_search.ingestion.readers import read_document_with_timeout
from rag_docs_search.storage.db import save_chunks
from rag_docs_search.storage.embeddings import embed_chunks
from rag_docs_search.storage.pipeline_status import register_files, get_pending_batch,set_status, get_stats, reset_in_progress, reset_in_scan_queue, PipelineStatus

log = logging.getLogger(__name__)

ALLOWED_DOCS_FORMATS = ['.pdf', '.docx', '.xlsx']

MODEL = "nomic-embed-text" # mxbai-embed-large / nomic-embed-text
# TABLE = "chunks_mxbai" # chunks_mxbai 


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    
    # collect all files
    all_files = list(CONTRACTS_DIR.glob("**/*"))
    all_files = [f for f in all_files if f.is_file() and f.suffix.lower() in ALLOWED_DOCS_FORMATS]
    if PIPELINE_LIMIT:
              all_files = all_files[:PIPELINE_LIMIT]
    log.info(f"Found {len(all_files)} files")
    
    # store in DB
    register_files(all_files)
    
    # statistics
    log.info(get_stats())
    
    #batch processing
    reset_in_progress()
    # reset_in_scan_queue()
    while True:
        batch = get_pending_batch(PIPELINE_BATCH_SIZE)
        if not batch:
            break
        
        for file in batch:
            try:
                batch_start = time.time()
                file_path = file["file_path"]
                set_status(file_path, PipelineStatus.IN_PROGRESS)
                doc = read_document_with_timeout(file_path)
                if doc is None:
                    set_status(file_path, PipelineStatus.SCAN_QUEUE)
                    continue
                chunks = chunk_document(doc, file["doc_name"])
                chunks = embed_chunks(chunks, MODEL)
                save_chunks(chunks)
                set_status(file_path, PipelineStatus.DONE)
            except Exception as e:
                if "ocr" in str(e).lower() or "timeout" in str(e).lower():
                    set_status(file_path, PipelineStatus.SCAN_QUEUE)
                else:
                    set_status(file_path, PipelineStatus.FAILED, error=str(e))
                log.error(f"Failed: {file_path} — {e}")  
                    
        
        elapsed = time.time() - batch_start
        stats = get_stats()
        done = stats.get("done", 0)
        log.info(f"Batch done in {elapsed:.1f}s | {stats}")
            
            
            
        
    
    

