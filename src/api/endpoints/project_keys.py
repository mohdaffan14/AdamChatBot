"""
Project API Key Management endpoints.
Handles secure generation, validation, and management of project-level API keys using JWT.
"""

from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Dict, Optional, List
import secrets
import hashlib
from datetime import datetime, timedelta
import jwt
import os
import json

router = APIRouter(
    prefix="/project-keys",
    tags=["Project API Keys"],
    responses={404: {"description": "Not found"}},
)

# JWT configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", secrets.token_urlsafe(32))
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_DAYS = 365

# JSON file path for Postman integration (not for primary storage)
POSTMAN_JSON_FILE = "project_api_keys_for_postman.json"

# In-memory storage for project API keys (primary storage)
# Format: {key_id: {name, hashed_key, created_at, expires_at, is_active}}
project_keys = {}

# Temporary storage for full keys for Postman integration
# Format: {key_id: {full_key, created_at}}
temp_full_keys = {}

# Pydantic models
class ProjectKeyCreateRequest(BaseModel):
    name: str
    expires_in_days: Optional[int] = None  # None means no expiration

class ProjectKeyCreateResponse(BaseModel):
    name: str
    key: str  # Full key only returned on creation
    key_id: str
    created_at: str
    expires_at: Optional[str] = None

class ProjectKeyResponse(BaseModel):
    name: str
    key_id: str
    key_masked: str
    created_at: str
    expires_at: Optional[str] = None
    is_active: bool

class ProjectKeyListResponse(BaseModel):
    keys: List[ProjectKeyResponse]

class ProjectKeyValidateResponse(BaseModel):
    valid: bool
    name: str
    key_id: str
    expires_at: Optional[str] = None

def generate_key_id() -> str:
    """Generate a unique key ID."""
    return secrets.token_urlsafe(16)

def generate_api_key(key_id: str, name: str, expires_at: Optional[str] = None) -> str:
    """Generate a secure JWT-based API key."""
    # Create payload
    payload = {
        "key_id": key_id,
        "name": name,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(days=JWT_EXPIRATION_DAYS)
    }
    
    # Add custom expiration if provided
    if expires_at:
        payload["custom_exp"] = expires_at
    
    # Generate JWT token
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return token

def save_postman_json(keys_data):
    """Save keys data to JSON file for Postman integration."""
    try:
        with open(POSTMAN_JSON_FILE, 'w') as f:
            json.dump(keys_data, f, indent=2)
        return True
    except Exception:
        return False

def cleanup_expired_temp_keys():
    """Clean up expired temporary full keys (older than 1 hour)."""
    current_time = datetime.now()
    expired_keys = []
    
    for key_id, key_data in temp_full_keys.items():
        created_at = datetime.fromisoformat(key_data["created_at"])
        # Remove keys older than 1 hour
        if (current_time - created_at).total_seconds() > 3600:
            expired_keys.append(key_id)
    
    for key_id in expired_keys:
        del temp_full_keys[key_id]

def update_postman_json():
    """Update the Postman JSON file with current keys data."""
    # Clean up expired temporary keys
    cleanup_expired_temp_keys()
    
    # Prepare data for Postman integration
    keys_data = {
        "info": {
            "name": "Project API Keys",
            "description": "Current project API keys for Postman integration",
            "generated_at": datetime.now().isoformat()
        },
        "keys": []
    }
    
    for key_id, key_data in project_keys.items():
        # Check if we have the full key in temp storage
        full_key_info = temp_full_keys.get(key_id, {"full_key": "", "created_at": ""})
        full_key = full_key_info["full_key"]
        
        keys_data["keys"].append({
            "name": key_data["name"],
            "key_id": key_id,
            "full_key": full_key,  # Full key for Postman integration
            "key_masked": key_data["hashed_key"][:8] + "*" * 16 + key_data["hashed_key"][-8:] if len(key_data["hashed_key"]) > 16 else "*" * len(key_data["hashed_key"]),
            "created_at": key_data["created_at"],
            "expires_at": key_data["expires_at"],
            "is_active": key_data["is_active"]
        })
    
    save_postman_json(keys_data)

def verify_jwt_key(provided_key: str) -> Optional[Dict]:
    """Verify a JWT-based API key and return key info if valid."""
    try:
        # Decode the JWT token
        payload = jwt.decode(provided_key, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        
        # Extract key information
        key_id = payload.get("key_id")
        name = payload.get("name")
        custom_exp = payload.get("custom_exp")
        
        # Check if key exists in our storage
        if key_id not in project_keys:
            return None
            
        key_data = project_keys[key_id]
        
        # Check if key is active
        if not key_data["is_active"]:
            return None
            
        # Check custom expiration if set
        if custom_exp:
            expires_at = datetime.fromisoformat(custom_exp)
            if datetime.now() > expires_at:
                return None
                
        return {
            "key_id": key_id,
            "name": name,
            "expires_at": custom_exp,
            "is_active": key_data["is_active"]
        }
        
    except jwt.ExpiredSignatureError:
        # Token has expired
        return None
    except jwt.InvalidTokenError:
        # Invalid token
        return None

def mask_key(key: str) -> str:
    """Mask an API key for secure display."""
    if not key:
        return "Not set"
    # For JWT, we'll mask the middle part
    parts = key.split('.')
    if len(parts) >= 3:
        return parts[0] + "." + "*" * len(parts[1]) + "." + parts[2][:8] + "*" * (len(parts[2]) - 8) if len(parts[2]) > 8 else "*" * len(parts[2])
    return key[:8] + "*" * (len(key) - 16) + key[-8:] if len(key) > 16 else "*" * len(key)

@router.get("/", response_model=ProjectKeyListResponse)
async def list_project_keys():
    """List all project API keys (masked for security)."""
    keys_list = []
    for key_id, key_data in project_keys.items():
        keys_list.append(ProjectKeyResponse(
            name=key_data["name"],
            key_id=key_id,
            key_masked=mask_key(key_data["hashed_key"]),  # Mask the hash for display
            created_at=key_data["created_at"],
            expires_at=key_data["expires_at"],
            is_active=key_data["is_active"]
        ))
    
    # Update Postman JSON file
    update_postman_json()
    
    return ProjectKeyListResponse(keys=keys_list)

@router.post("/", response_model=ProjectKeyCreateResponse)
async def create_project_key(request: ProjectKeyCreateRequest):
    """Create a new project API key using JWT."""
    # Generate key ID
    key_id = generate_key_id()
    
    # Calculate expiration
    expires_at = None
    if request.expires_in_days:
        expires_at = (datetime.now() + timedelta(days=request.expires_in_days)).isoformat()
    
    # Generate JWT-based API key
    api_key = generate_api_key(key_id, request.name, expires_at)
    
    # Store key information (we'll store a hash for verification purposes)
    hashed_key = hashlib.sha256(api_key.encode()).hexdigest()
    
    project_keys[key_id] = {
        "name": request.name,
        "hashed_key": hashed_key,
        "created_at": datetime.now().isoformat(),
        "expires_at": expires_at,
        "is_active": True
    }
    
    # Store full key temporarily for Postman integration
    temp_full_keys[key_id] = {
        "full_key": api_key,
        "created_at": datetime.now().isoformat()
    }
    
    # Update Postman JSON file
    update_postman_json()
    
    return ProjectKeyCreateResponse(
        name=request.name,
        key=api_key,  # Return full key only on creation
        key_id=key_id,
        created_at=project_keys[key_id]["created_at"],
        expires_at=expires_at
    )

@router.get("/{key_id}", response_model=ProjectKeyResponse)
async def get_project_key(key_id: str):
    """Get details of a specific project API key."""
    if key_id not in project_keys:
        raise HTTPException(status_code=404, detail="Project API key not found")
    
    key_data = project_keys[key_id]
    return ProjectKeyResponse(
        name=key_data["name"],
        key_id=key_id,
        key_masked=mask_key(key_data["hashed_key"]),  # Mask the hash for display
        created_at=key_data["created_at"],
        expires_at=key_data["expires_at"],
        is_active=key_data["is_active"]
    )

@router.delete("/{key_id}", response_model=ProjectKeyResponse)
async def delete_project_key(key_id: str):
    """Delete (deactivate) a project API key."""
    if key_id not in project_keys:
        raise HTTPException(status_code=404, detail="Project API key not found")
    
    # Instead of deleting, we deactivate the key for audit purposes
    project_keys[key_id]["is_active"] = False
    
    # Update Postman JSON file
    update_postman_json()
    
    key_data = project_keys[key_id]
    return ProjectKeyResponse(
        name=key_data["name"],
        key_id=key_id,
        key_masked=mask_key(key_data["hashed_key"]),
        created_at=key_data["created_at"],
        expires_at=key_data["expires_at"],
        is_active=False
    )

@router.post("/validate", response_model=ProjectKeyValidateResponse)
async def validate_project_key(authorization: str = Header(...)):
    """Validate a project API key using JWT."""
    # Extract key from Authorization header (format: "Bearer <key>")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format")
    
    provided_key = authorization[7:]  # Remove "Bearer " prefix
    
    # Verify the JWT key
    key_info = verify_jwt_key(provided_key)
    
    if not key_info:
        return ProjectKeyValidateResponse(
            valid=False,
            name="",
            key_id="",
            expires_at=None
        )
    
    return ProjectKeyValidateResponse(
        valid=True,
        name=key_info["name"],
        key_id=key_info["key_id"],
        expires_at=key_info["expires_at"]
    )