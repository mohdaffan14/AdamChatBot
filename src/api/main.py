"""
FastAPI backend server for the AI Chatbot.
This provides API endpoints for advanced features without changing the Streamlit UI.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import os
import json
from dotenv import load_dotenv
import asyncio
import tempfile
from pathlib import Path

# Import the new endpoint routers directly
from src.api.endpoints.keys import router as keys_router
from src.api.endpoints.files import router as files_router
from src.api.endpoints.config import router as config_router
from src.api.endpoints.rag import router as rag_router
from src.api.endpoints.project_keys import router as project_keys_router

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="AI Chatbot Backend API",
    description="Backend API for advanced features of the AI Chatbot",
    version="1.0.0"
)

# Add CORS middleware to allow frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the new endpoint routers
app.include_router(keys_router)
app.include_router(files_router)
app.include_router(config_router)
app.include_router(rag_router)
app.include_router(project_keys_router)

# Pydantic models for request/response
class APIKeyRequest(BaseModel):
    service: str
    key: str

class APIKeyResponse(BaseModel):
    service: str
    key_masked: str
    updated: bool

class FileUploadResponse(BaseModel):
    filename: str
    size_mb: float
    chunks: int
    status: str

class ConfigUpdateRequest(BaseModel):
    setting: str
    value: str

class ConfigResponse(BaseModel):
    setting: str
    value: str
    updated: bool

# In-memory storage for API keys (in production, use a secure database)
api_keys = {
    "gemini": os.getenv("GEMINI_API_KEY", ""),
    "jina": os.getenv("JINA_API_KEY", ""),
    "supabase": os.getenv("SUPABASE_KEY", "")
}

# Configuration settings
config_settings = {
    "max_file_size_mb": 300,
    "chunk_size_mb": 50,
    "processing_timeout": 300
}

@app.get("/")
async def root():
    """Root endpoint for API health check."""
    return {"message": "AI Chatbot Backend API is running", "version": "1.0.0"}

@app.get("/status")
async def get_status():
    """Get system status."""
    return {
        "api_keys_configured": {service: bool(key) for service, key in api_keys.items()},
        "config": config_settings,
        "uptime": "Backend API is running"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)