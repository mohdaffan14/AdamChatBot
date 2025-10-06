"""
RAG (Retrieval-Augmented Generation) endpoints.
Handles document upload, processing, and retrieval for enhanced AI responses.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import tempfile
import uuid
from pathlib import Path
import asyncio
from src.utils.embeddings import embedder
from src.utils.supabase_client import create_supabase_client

router = APIRouter(
    prefix="/rag",
    tags=["RAG"],
    responses={404: {"description": "Not found"}},
)

# Pydantic models
class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str

class DocumentProcessResponse(BaseModel):
    document_id: str
    status: str
    chunks_processed: int
    message: str

class DocumentQueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class DocumentQueryResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]]
    top_k: int

class DocumentListResponse(BaseModel):
    documents: List[Dict[str, Any]]

class DocumentDeleteResponse(BaseModel):
    document_id: str
    deleted: bool
    message: str

# In-memory storage for document processing status (in production, use a database)
document_processing_status = {}

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap
        if start >= len(text):
            break
    return chunks

async def process_document_background(document_id: str, file_path: str, filename: str):
    """Process document in the background."""
    try:
        # Update status
        document_processing_status[document_id] = {
            "status": "processing",
            "chunks_processed": 0,
            "total_chunks": 0,
            "filename": filename
        }
        
        print(f"DEBUG: Processing document {document_id} from file {file_path}")
        
        # Read document content
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        print(f"DEBUG: Read content length: {len(content)}")
        
        # Handle case where content might be empty
        if not content.strip():
            print("DEBUG: Content is empty, trying binary read")
            # Try reading as binary and decoding
            with open(file_path, 'rb') as f:
                binary_content = f.read()
                try:
                    content = binary_content.decode('utf-8', errors='ignore')
                except Exception:
                    content = str(binary_content)
        
        print(f"DEBUG: Final content length: {len(content)}")
        
        # Split into chunks
        chunks = chunk_text(content)
        document_processing_status[document_id]["total_chunks"] = len(chunks)
        
        print(f"DEBUG: Split into {len(chunks)} chunks")
        
        # Process each chunk
        processed_chunks = 0
        for i, chunk in enumerate(chunks):
            # Skip empty chunks
            if not chunk.strip():
                print(f"DEBUG: Skipping empty chunk {i}")
                continue
                
            print(f"DEBUG: Processing chunk {i} with length {len(chunk)}")
                
            # Generate embedding for the chunk
            try:
                embedding = embedder.get_embedding(chunk)
                
                # Convert embedding to list for JSON serialization
                embedding_list = embedding.tolist()
                
                # Store in Supabase (without document_id since it doesn't exist in the schema)
                supabase = get_supabase_client()
                data = supabase.table("document_embeddings").insert({
                    "document_text": chunk,
                    "embedding": embedding_list,
                    "source": filename,
                    "metadata": {"chunk_index": i}  # Store chunk index in metadata instead
                }).execute()
                
                processed_chunks += 1
                document_processing_status[document_id]["chunks_processed"] = processed_chunks
                
                print(f"DEBUG: Successfully processed chunk {i}, total processed: {processed_chunks}")
                
                # Small delay to prevent overwhelming the system
                await asyncio.sleep(0.01)
                
            except Exception as e:
                print(f"Error processing chunk {i}: {str(e)}")
                continue
        
        # Update final status
        document_processing_status[document_id]["status"] = "completed"
        document_processing_status[document_id]["message"] = f"Processed {processed_chunks} chunks"
        
        print(f"DEBUG: Completed processing document {document_id} with {processed_chunks} chunks")
        
        # Clean up temporary file
        if os.path.exists(file_path):
            os.remove(file_path)
            
    except Exception as e:
        print(f"DEBUG: Error processing document {document_id}: {str(e)}")
        document_processing_status[document_id]["status"] = "error"
        document_processing_status[document_id]["message"] = str(e)
        # Clean up temporary file
        if os.path.exists(file_path):
            os.remove(file_path)

def get_supabase_client():
    """Get Supabase client instance."""
    return create_supabase_client()

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Upload a document for RAG processing."""
    try:
        # Generate unique document ID (use filename as the identifier)
        document_id = file.filename
        
        # Create temporary file for processing
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            temp_filename = temp_file.name
            
            # Save file content to temporary file
            content = await file.read()
            temp_file.write(content)
        
        # Store initial status
        document_processing_status[document_id] = {
            "filename": file.filename,
            "status": "uploaded",
            "temp_file_path": temp_filename,
            "size": len(content)
        }
        
        # Start background processing
        background_tasks.add_task(process_document_background, document_id, temp_filename, file.filename)
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            status="uploaded",
            message="Document uploaded successfully. Processing started in background."
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/status/{document_id}", response_model=DocumentProcessResponse)
async def get_document_status(document_id: str):
    """Get the processing status of a document."""
    if document_id not in document_processing_status:
        raise HTTPException(status_code=404, detail="Document not found")
    
    doc_info = document_processing_status[document_id]
    
    return DocumentProcessResponse(
        document_id=document_id,
        status=doc_info["status"],
        chunks_processed=doc_info.get("chunks_processed", 0),
        message=doc_info.get("message", "")
    )

@router.post("/query", response_model=DocumentQueryResponse)
async def query_documents(request: DocumentQueryRequest):
    """Query documents using similarity search."""
    try:
        # Generate embedding for the query
        query_embedding = embedder.get_embedding(request.query)
        query_embedding_list = query_embedding.tolist()
        
        # Use the match_documents function for similarity search
        supabase = get_supabase_client()
        response = supabase.rpc("match_documents", {
            "query_embedding": query_embedding_list,
            "match_threshold": 0.1,
            "match_count": request.top_k
        }).execute()
        
        # Format results
        results = []
        for item in response.data:
            results.append({
                "document_text": item["document_text"],
                "source": item["source"],
                "similarity": item.get("similarity", 0)
            })
        
        return DocumentQueryResponse(
            query=request.query,
            results=results,
            top_k=request.top_k
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

@router.get("/documents", response_model=DocumentListResponse)
async def list_documents():
    """List all processed documents."""
    try:
        # Get unique document sources from embeddings table
        supabase = get_supabase_client()
        response = supabase.table("document_embeddings").select("source").order("source").execute()
        
        # Extract unique sources
        sources = list(set([item["source"] for item in response.data]))
        
        # Format as document list
        documents = []
        for source in sources:
            documents.append({
                "filename": source,
                "status": "processed"
            })
        
        return DocumentListResponse(documents=documents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")

@router.delete("/documents/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(document_id: str):
    """Delete a document and its embeddings."""
    try:
        # Delete embeddings for this document (using source as the identifier)
        supabase = get_supabase_client()
        response = supabase.table("document_embeddings").delete().eq("source", document_id).execute()
        
        # Remove from processing status if exists
        if document_id in document_processing_status:
            del document_processing_status[document_id]
        
        return DocumentDeleteResponse(
            document_id=document_id,
            deleted=True,
            message=f"Deleted {len(response.data)} embeddings for document {document_id}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")