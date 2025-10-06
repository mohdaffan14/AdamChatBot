"""
Configuration Service.
Handles runtime configuration management with hot reloading capabilities.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

router = APIRouter(
    prefix="/config",
    tags=["Configuration"],
    responses={404: {"description": "Not found"}},
)

# Pydantic models
class ConfigUpdateRequest(BaseModel):
    setting: str
    value: str

class ConfigResponse(BaseModel):
    setting: str
    value: str
    updated: bool

class ConfigBulkUpdateRequest(BaseModel):
    settings: Dict[str, Any]

class ConfigListResponse(BaseModel):
    settings: Dict[str, Any]

# Default configuration settings
default_config_settings = {
    "max_file_size_mb": 300,
    "chunk_size_mb": 50,
    "processing_timeout": 300,
    "api_host": "0.0.0.0",
    "api_port": 8000,
    "reload_enabled": True,
    "log_level": "info",
    "cors_origins": ["*"],
    "max_workers": 4,
    "queue_size": 100
}

# Load configuration from environment variables or use defaults
config_settings = {}
for key, default_value in default_config_settings.items():
    env_key = f"BACKEND_{key.upper()}"
    env_value = os.getenv(env_key)
    
    if env_value is not None:
        # Try to convert to appropriate type
        if isinstance(default_value, bool):
            config_settings[key] = env_value.lower() in ('true', '1', 'yes', 'on')
        elif isinstance(default_value, int):
            try:
                config_settings[key] = int(env_value)
            except ValueError:
                config_settings[key] = default_value
        elif isinstance(default_value, float):
            try:
                config_settings[key] = float(env_value)
            except ValueError:
                config_settings[key] = default_value
        elif isinstance(default_value, list):
            try:
                config_settings[key] = json.loads(env_value)
            except json.JSONDecodeError:
                config_settings[key] = default_value
        else:
            config_settings[key] = env_value
    else:
        config_settings[key] = default_value

def get_config_value(key: str) -> Any:
    """Get a configuration value."""
    return config_settings.get(key, default_config_settings.get(key))

def update_config_value(key: str, value: Any) -> bool:
    """Update a configuration value."""
    # Validate the key exists in default config
    if key not in default_config_settings:
        # Allow new keys to be added
        default_config_settings[key] = value
    
    # Convert value to appropriate type based on default
    default_value = default_config_settings[key]
    
    if isinstance(default_value, bool):
        config_settings[key] = str(value).lower() in ('true', '1', 'yes', 'on')
    elif isinstance(default_value, int):
        try:
            config_settings[key] = int(value)
        except ValueError:
            config_settings[key] = default_value
    elif isinstance(default_value, float):
        try:
            config_settings[key] = float(value)
        except ValueError:
            config_settings[key] = default_value
    elif isinstance(default_value, list):
        if isinstance(value, str):
            try:
                config_settings[key] = json.loads(value)
            except json.JSONDecodeError:
                config_settings[key] = default_value
        else:
            config_settings[key] = value
    else:
        config_settings[key] = str(value)
    
    # Also update environment variable
    os.environ[f"BACKEND_{key.upper()}"] = str(config_settings[key])
    
    return True

@router.get("/", response_model=ConfigListResponse)
async def get_all_config():
    """Get all configuration settings."""
    return ConfigListResponse(settings=config_settings)

@router.get("/{setting}", response_model=ConfigResponse)
async def get_config(setting: str):
    """Get a specific configuration setting."""
    if setting not in config_settings:
        raise HTTPException(status_code=404, detail="Setting not found")
    
    return ConfigResponse(
        setting=setting,
        value=str(config_settings[setting]),
        updated=False
    )

@router.post("/", response_model=ConfigResponse)
async def update_config_endpoint(request: ConfigUpdateRequest):
    """Update a configuration setting."""
    try:
        update_config_value(request.setting, request.value)
        
        return ConfigResponse(
            setting=request.setting,
            value=str(config_settings[request.setting]),
            updated=True
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to update config: {str(e)}")

@router.post("/bulk", response_model=ConfigListResponse)
async def bulk_update_config(request: ConfigBulkUpdateRequest):
    """Update multiple configuration settings."""
    try:
        updated_settings = {}
        for key, value in request.settings.items():
            update_config_value(key, value)
            updated_settings[key] = config_settings[key]
        
        return ConfigListResponse(settings=updated_settings)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to update config: {str(e)}")

@router.post("/reload")
async def reload_config():
    """Reload configuration from environment variables."""
    global config_settings
    
    # Reload from environment
    for key, default_value in default_config_settings.items():
        env_key = f"BACKEND_{key.upper()}"
        env_value = os.getenv(env_key)
        
        if env_value is not None:
            # Try to convert to appropriate type
            if isinstance(default_value, bool):
                config_settings[key] = env_value.lower() in ('true', '1', 'yes', 'on')
            elif isinstance(default_value, int):
                try:
                    config_settings[key] = int(env_value)
                except ValueError:
                    config_settings[key] = default_value
            elif isinstance(default_value, float):
                try:
                    config_settings[key] = float(env_value)
                except ValueError:
                    config_settings[key] = default_value
            elif isinstance(default_value, list):
                try:
                    config_settings[key] = json.loads(env_value)
                except json.JSONDecodeError:
                    config_settings[key] = default_value
            else:
                config_settings[key] = env_value
        else:
            config_settings[key] = default_value
    
    return {"message": "Configuration reloaded", "settings": config_settings}