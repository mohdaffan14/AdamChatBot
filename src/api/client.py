"""
Client module for communicating with the FastAPI backend.
This module can be used by the Streamlit frontend to access backend features.
"""

import requests
from typing import Optional, Dict, Any, List
import json

class BackendAPIClient:
    """Client for communicating with the FastAPI backend."""
    
    def __init__(self, base_url: str = "http://localhost:8080"):
        """Initialize the backend API client."""
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_status(self) -> Dict[str, Any]:
        """Get backend API status."""
        try:
            response = self.session.get(f"{self.base_url}/status")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    # API Key Management Methods
    def list_api_keys(self) -> Dict[str, Any]:
        """List all API keys (masked for security)."""
        try:
            response = self.session.get(f"{self.base_url}/api-keys/")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_api_key(self, service: str) -> Dict[str, Any]:
        """Get masked API key for a service."""
        try:
            response = self.session.get(f"{self.base_url}/api-keys/{service}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def update_api_key(self, service: str, key: str) -> Dict[str, Any]:
        """Update API key for a service."""
        try:
            response = self.session.post(
                f"{self.base_url}/api-keys",
                json={"service": service, "key": key}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def delete_api_key(self, service: str) -> Dict[str, Any]:
        """Delete API key for a service."""
        try:
            response = self.session.delete(f"{self.base_url}/api-keys/{service}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    # File Handling Methods
    def upload_file(self, file_path: str, max_size_mb: int = 300, chunk_size_mb: int = 50) -> Dict[str, Any]:
        """Upload a large file to the backend."""
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                data = {'max_size_mb': max_size_mb, 'chunk_size_mb': chunk_size_mb}
                response = self.session.post(
                    f"{self.base_url}/files/upload",
                    files=files,
                    data=data
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def process_file(self, file_id: str, chunk_size_mb: int = 50) -> Dict[str, Any]:
        """Start processing an uploaded file."""
        try:
            response = self.session.post(
                f"{self.base_url}/files/process/{file_id}",
                data={"chunk_size_mb": chunk_size_mb}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_file_status(self, file_id: str) -> Dict[str, Any]:
        """Get the processing status of a file."""
        try:
            response = self.session.get(f"{self.base_url}/files/status/{file_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def cleanup_file(self, file_id: str) -> Dict[str, Any]:
        """Clean up temporary files after processing."""
        try:
            response = self.session.delete(f"{self.base_url}/files/cleanup/{file_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    # Configuration Methods
    def get_all_config(self) -> Dict[str, Any]:
        """Get all configuration settings."""
        try:
            response = self.session.get(f"{self.base_url}/config/")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_config(self, setting: Optional[str] = None) -> Dict[str, Any]:
        """Get configuration setting(s)."""
        try:
            if setting:
                response = self.session.get(f"{self.base_url}/config/{setting}")
            else:
                response = self.session.get(f"{self.base_url}/config")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def update_config(self, setting: str, value: str) -> Dict[str, Any]:
        """Update configuration setting."""
        try:
            response = self.session.post(
                f"{self.base_url}/config",
                json={"setting": setting, "value": value}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def bulk_update_config(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """Update multiple configuration settings."""
        try:
            response = self.session.post(
                f"{self.base_url}/config/bulk",
                json={"settings": settings}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    # RAG Methods
    def upload_document(self, file_path: str) -> Dict[str, Any]:
        """Upload a document for RAG processing."""
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = self.session.post(
                    f"{self.base_url}/rag/upload",
                    files=files
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_document_status(self, document_id: str) -> Dict[str, Any]:
        """Get the processing status of a document."""
        try:
            response = self.session.get(f"{self.base_url}/rag/status/{document_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def query_documents(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Query documents using similarity search."""
        try:
            response = self.session.post(
                f"{self.base_url}/rag/query",
                json={"query": query, "top_k": top_k}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def list_documents(self) -> Dict[str, Any]:
        """List all processed documents."""
        try:
            response = self.session.get(f"{self.base_url}/rag/documents")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def delete_document(self, document_id: str) -> Dict[str, Any]:
        """Delete a document and its embeddings."""
        try:
            response = self.session.delete(f"{self.base_url}/rag/documents/{document_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

# Global instance
backend_client = BackendAPIClient()

# Example usage (for testing):
if __name__ == "__main__":
    client = BackendAPIClient()
    
    # Test connection
    print("Backend Status:", client.get_status())
    
    # Test API key management
    print("API Keys:", client.list_api_keys())
    print("Gemini API Key:", client.get_api_key("gemini"))
    
    # Test configuration
    print("All Config:", client.get_all_config())
    print("Max File Size:", client.get_config("max_file_size_mb"))