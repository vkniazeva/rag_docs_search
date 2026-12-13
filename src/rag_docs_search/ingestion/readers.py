import logging
import time
from multiprocessing import Process, Queue
from pathlib import Path
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
from docling.datamodel.document import DoclingDocument
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import PdfFormatOption

from rag_docs_search.config import CONTRACTS_DIR, PARSE_TIMEOUT

log = logging.getLogger(__name__)

for _noisy in ("docling", "docling_core", "docling_ibm_models", "httpx", "huggingface_hub"):
    logging.getLogger(_noisy).setLevel(logging.WARNING)

SUPPORTED_FORMATS = {".pdf", ".docx", ".xlsx"}


def _build_converter() -> DocumentConverter:
    pdf_options = PdfPipelineOptions(do_table_structure=True)
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_options)}
    )


def _parse_worker(file_path: str, queue: Queue) -> None:
    try:
        doc = _build_converter().convert(Path(file_path)).document
        queue.put(("ok", doc))
    except Exception as e:
        queue.put(("error", str(e)))


def read_document_with_timeout(file_path: str | Path) -> DoclingDocument | None:
    file_path = Path(file_path)
    queue = Queue()
    p = Process(target=_parse_worker, args=(str(file_path), queue))
    p.start()
    p.join(PARSE_TIMEOUT)

    if p.is_alive():
        p.terminate()
        p.join()
        log.warning(f"Timeout ({PARSE_TIMEOUT}s): {file_path.name}")
        return None

    status, result = queue.get()
    if status == "ok":
        return result
    raise Exception(result)


def read_document(file_path: str | Path) -> DoclingDocument:
    file_path = Path(file_path)
    log.info(f"[{file_path.suffix.upper()[1:]}] Converting: {file_path.name}")
    t0 = time.time()
    result = _build_converter().convert(file_path)
    log.info(f"[{file_path.suffix.upper()[1:]}] Done in {time.time() - t0:.1f}s")
    return result.document


def read_all(directory: str | Path = CONTRACTS_DIR) -> dict[str, DoclingDocument]:
    directory = Path(directory)
    files = [f for f in directory.rglob("*") if f.is_file() and f.suffix.lower() in SUPPORTED_FORMATS]
    log.info(f"Found {len(files)} files in {directory}")
    documents = {}

    for i, file in enumerate(files, 1):
        log.info(f"[{i}/{len(files)}] Starting: {file.name}")
        documents[file.name] = read_document(file)

    log.info(f"All done: {len(documents)} documents loaded")
    return documents
