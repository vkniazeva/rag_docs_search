from pathlib import Path

from rag_docs_search.storage.db import get_connection

from enum import Enum

class PipelineStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    SCAN_QUEUE = "scan_queue"
    FAILED = "failed"


def register_files(file_paths: list[Path]) -> None:
    '''Registers files in the pipeline_status table with a 'pending' status'''
    con = get_connection()
    cur = con.cursor()
    
    for file_path in file_paths:
        doc_name = Path(file_path).name
        SQL_INSERT = """
            INSERT INTO pipeline_status (file_path, doc_name, status)
            VALUES (%s, %s, %s)
            ON CONFLICT (file_path) DO NOTHING;"""
        cur.execute(SQL_INSERT, (str(file_path), doc_name, PipelineStatus.PENDING.value))

    con.commit()
    cur.close()
    con.close()
    
def get_pending_batch(batch_size: int) -> list[dict]:
    '''Fetches a batch of files with 'pending' status
    output: list of dict (id, file_path, doc_name)'''
    
    conn = get_connection()
    cursor = conn.cursor()
    
    SQL_SELECT = """
        SELECT id, file_path, doc_name
        FROM pipeline_status
        WHERE status = %s
        LIMIT %s"""
    
    cursor.execute(SQL_SELECT, (PipelineStatus.PENDING.value, batch_size,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [dict(zip(['id', 'file_path', 'doc_name'], row)) for row in rows]


def set_status(file_path: str, status: str, error: str = None) -> None:
    '''Updates status for a given file'''
    conn = get_connection()
    cursor = conn.cursor()
    
    UPDATE_QUERY = """
        UPDATE pipeline_status
        SET status = %s, error = %s, updated_at = now()
        WHERE file_path = %s"""
    cursor.execute(UPDATE_QUERY, (status.value, error, file_path))   
    
    conn.commit()
    cursor.close()
    conn.close()

def get_stats() -> dict:
    '''Counts number of files by status (for monitoring)'''     
    conn = get_connection()
    cursor = conn.cursor()
    
    SELECT_QUERY = """
        SELECT status, COUNT(*)
        FROM pipeline_status
        GROUP BY status"""
    
    cursor.execute(SELECT_QUERY)
    rows = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return {row[0]: row[1] for row in rows}

def reset_in_progress() -> None:
      conn = get_connection()
      cursor = conn.cursor()
      cursor.execute("""
          UPDATE pipeline_status SET status = %s WHERE status = %s
      """, (PipelineStatus.PENDING.value, PipelineStatus.IN_PROGRESS.value))
      conn.commit()
      cursor.close()
      conn.close()

def reset_in_scan_queue() -> None:
      conn = get_connection()
      cursor = conn.cursor()
      cursor.execute("""
          UPDATE pipeline_status SET status = %s WHERE status = %s
      """, (PipelineStatus.PENDING.value, PipelineStatus.SCAN_QUEUE.value))
      conn.commit()
      cursor.close()
      conn.close()      

        
    
    