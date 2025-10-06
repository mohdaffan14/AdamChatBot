"""
API Key Management endpoints.
Handles secure storage, retrieval, and management of API keys for different services.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

router = APIRouter(
    prefix="/api-keys",
    tags=["API Keys"],
    responses={404: {"description": "Not found"}},
)

# Pydantic models
class APIKeyRequest(BaseModel):
    service: str
    key: str

class APIKeyResponse(BaseModel):
    service: str
    key_masked: str
    updated: bool

class APIKeyListResponse(BaseModel):
    keys: Dict[str, str]

# In-memory storage for API keys (in production, use a secure database)
# Initialize with environment variables
api_keys = {
    # Gemini as the primary AI service
    "gemini": os.getenv("GEMINI_API_KEY", ""),
    "jina": os.getenv("JINA_API_KEY", ""),
    "supabase": os.getenv("SUPABASE_KEY", ""),
    "openai": os.getenv("OPENAI_API_KEY", ""),
}

def mask_key(key: str) -> str:
    """Mask an API key for secure display."""
    if not key:
        return "Not set"
    return key[:8] + "*" * (len(key) - 16) + key[-8:] if len(key) > 16 else "*" * len(key)

@router.get("/", response_model=APIKeyListResponse)
async def list_api_keys():
    """List all API keys (masked for security)."""
    masked_keys = {service: mask_key(key) for service, key in api_keys.items()}
    return APIKeyListResponse(keys=masked_keys)

@router.get("/{service}", response_model=APIKeyResponse)
async def get_api_key(service: str):
    """Get masked API key for a specific service."""
    if service not in api_keys:
        # Check if it's a new service
        api_keys[service] = ""
    
    key = api_keys[service]
    return APIKeyResponse(
        service=service,
        key_masked=mask_key(key),
        updated=False
    )

@router.post("/", response_model=APIKeyResponse)
async def update_api_key(request: APIKeyRequest):
    """Update API key for a service."""
    # Update in-memory storage
    api_keys[request.service] = request.key
    
    # Also update environment variable
    os.environ[f"{request.service.upper()}_API_KEY"] = request.key
    
    return APIKeyResponse(
        service=request.service,
        key_masked=mask_key(request.key),
        updated=True
    )

@router.delete("/{service}", response_model=APIKeyResponse)
async def delete_api_key(service: str):
    """Delete API key for a service."""
    if service not in api_keys:
        raise HTTPException(status_code=404, detail="Service not found")
    
    # Remove from in-memory storage
    api_keys[service] = ""
    
    # Remove environment variable
    env_key = f"{service.upper()}_API_KEY"
    if env_key in os.environ:
        del os.environ[env_key]
    
    return APIKeyResponse(
        service=service,
        key_masked="Not set",
        updated=True
    )