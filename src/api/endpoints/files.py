"""
File Handling endpoints.
Handles large file uploads (200-300MB) with chunking and streaming capabilities.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List
import os
import tempfile
import asyncio
import hashlib
from pathlib import Path
import shutil

router = APIRouter(
    prefix="/files",
    tags=["File Handling"],
    responses={404: {"description": "Not found"}},
)

# Pydantic models
class FileUploadResponse(BaseModel):
    filename: str
    size_mb: float
    chunks: int
    status: str
    file_id: str

class FileProcessResponse(BaseModel):
    file_id: str
    status: str
    message: str

class FileStatusResponse(BaseModel):
    file_id: str
    filename: str
    status: str
    size_mb: float
    chunks_processed: int
    processing_complete: bool

# In-memory storage for file processing status (in production, use a database)
file_processing_status = {}

def calculate_file_id(file_content: bytes) -> str:
    """Calculate a unique ID for a file based on its content."""
    return hashlib.sha256(file_content).hexdigest()[:16]

async def process_file_chunked(file_path: str, chunk_size_mb: int = 50):
    """Process a large file in chunks asynchronously."""
    chunk_size = chunk_size_mb * 1024 * 1024  # Convert to bytes
    chunks_processed = 0
    
    try:
        file_size = os.path.getsize(file_path)
        file_id = Path(file_path).stem
        
        # Update status
        file_processing_status[file_id] = {
            "status": "processing",
            "chunks_processed": 0,
            "total_chunks": (file_size // chunk_size) + 1,
            "size_mb": file_size / (1024 * 1024)
        }
        
        # Process file in chunks
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                
                # Simulate processing (in real implementation, do actual work here)
                await asyncio.sleep(0.1)  # Simulate async processing
                chunks_processed += 1
                
                # Update status
                file_processing_status[file_id]["chunks_processed"] = chunks_processed
        
        # Mark as complete
        file_processing_status[file_id]["status"] = "complete"
        file_processing_status[file_id]["processing_complete"] = True
        
        return True
    except Exception as e:
        file_id = Path(file_path).stem
        if file_id in file_processing_status:
            file_processing_status[file_id]["status"] = "error"
            file_processing_status[file_id]["error"] = str(e)
        raise HTTPException(status_code=500, detail=f"File processing failed: {str(e)}")

@router.post("/upload", response_model=FileUploadResponse)
async def upload_large_file(
    file: UploadFile = File(...),
    max_size_mb: Optional[int] = Form(300),
    chunk_size_mb: Optional[int] = Form(50)
):
    """Handle large file uploads (200-300MB) with chunking."""
    # Check file size
    file_size_mb = file.size / (1024 * 1024) if file.size else 0
    
    if file_size_mb > max_size_mb:
        raise HTTPException(
            status_code=400, 
            detail=f"File too large. Maximum size is {max_size_mb}MB"
        )
    
    if file_size_mb < 1:
        raise HTTPException(
            status_code=400, 
            detail="File too small. Minimum size is 1MB"
        )
    
    try:
        # Create temporary file for processing
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            temp_filename = temp_file.name
            
            # Save file content to temporary file
            content = await file.read()
            temp_file.write(content)
            
            # Calculate file ID
            file_id = calculate_file_id(content)
        
        # Store initial status
        file_processing_status[file_id] = {
            "filename": file.filename,
            "status": "uploaded",
            "size_mb": file_size_mb,
            "chunks_processed": 0,
            "processing_complete": False,
            "temp_file_path": temp_filename
        }
        
        return FileUploadResponse(
            filename=file.filename,
            size_mb=round(file_size_mb, 2),
            chunks=(file.size // (chunk_size_mb * 1024 * 1024)) + 1,
            status="uploaded",
            file_id=file_id
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/process/{file_id}", response_model=FileProcessResponse)
async def process_uploaded_file(
    file_id: str,
    background_tasks: BackgroundTasks,
    chunk_size_mb: Optional[int] = Form(50)
):
    """Start processing an uploaded file in the background."""
    if file_id not in file_processing_status:
        raise HTTPException(status_code=404, detail="File not found")
    
    file_info = file_processing_status[file_id]
    if file_info["status"] != "uploaded":
        raise HTTPException(status_code=400, detail="File not in uploaded state")
    
    # Start background processing
    background_tasks.add_task(process_file_chunked, file_info["temp_file_path"], chunk_size_mb)
    
    return FileProcessResponse(
        file_id=file_id,
        status="processing_started",
        message=f"File processing started for {file_info['filename']}"
    )

@router.get("/status/{file_id}", response_model=FileStatusResponse)
async def get_file_processing_status(file_id: str):
    """Get the processing status of a file."""
    if file_id not in file_processing_status:
        raise HTTPException(status_code=404, detail="File not found")
    
    file_info = file_processing_status[file_id]
    
    return FileStatusResponse(
        file_id=file_id,
        filename=file_info.get("filename", "Unknown"),
        status=file_info["status"],
        size_mb=file_info.get("size_mb", 0),
        chunks_processed=file_info.get("chunks_processed", 0),
        processing_complete=file_info.get("processing_complete", False)
    )

@router.delete("/cleanup/{file_id}")
async def cleanup_file(file_id: str):
    """Clean up temporary files after processing."""
    if file_id not in file_processing_status:
        raise HTTPException(status_code=404, detail="File not found")
    
    file_info = file_processing_status[file_id]
    
    # Remove temporary file if it exists
    temp_file_path = file_info.get("temp_file_path")
    if temp_file_path and os.path.exists(temp_file_path):
        try:
            os.remove(temp_file_path)
        except Exception as e:
            pass  # Ignore cleanup errors
    
    # Remove from status tracking
    del file_processing_status[file_id]
    
    return {"message": "File cleanup completed", "file_id": file_id}