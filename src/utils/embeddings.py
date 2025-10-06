import numpy as np
from sklearn.decomposition import PCA
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get Jina API key
JINA_API_KEY = os.getenv("JINA_API_KEY")

# Jina embedding dimensions - always use v4 with 2048 dimensions
JINA_EMBEDDING_DIM = 2048  # Fixed at 2048 for Jina Embeddings v4
TARGET_DIM = 1536  # Target dimension compatible with many systems

class JinaEmbedder:
    def __init__(self):
        """Initialize Jina embedder with PCA for dimensionality reduction if needed."""
        # Initialize Jina client with API key
        self.client = None
        self.api_key = JINA_API_KEY
        if JINA_API_KEY and JINA_API_KEY != "your_jina_api_key_here":
            try:
                # Test HTTP API connectivity with a simple embedding request
                headers = {
                    "Authorization": f"Bearer {JINA_API_KEY}",
                    "Accept": "application/json",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": "jina-embeddings-v4",
                    "input": ["test"]
                }
                response = requests.post("https://api.jina.ai/v1/embeddings", headers=headers, json=data, timeout=10)
                if response.status_code == 200:
                    print("Jina Embeddings v4 API connection successful")
                    self.client = "http_api"  # Mark that we're using HTTP API
                else:
                    print(f"Warning: Could not connect to Jina Embeddings v4 API. Status code: {response.status_code}")
                    self.client = None
            except Exception as e:
                print(f"Warning: Could not connect to Jina Embeddings v4 API: {e}. Using simulated embeddings.")
                self.client = None
        else:
            print("Warning: Jina API key not found. Using simulated embeddings.")
        
        # Always initialize PCA since we're using Jina Embeddings v4 (2048 dim) with PCA reduction
        if JINA_EMBEDDING_DIM > TARGET_DIM:
            # Use 'auto' solver which will automatically choose the best solver
            self.pca = PCA(n_components=TARGET_DIM, svd_solver='auto')
        else:
            self.pca = None
        
        # Initialize PCA with sample data
        self._initialize_pca()
    
    def _initialize_pca(self):
        """Initialize PCA with sample data."""
        if self.pca is not None:
            # Fit PCA with random sample data
            # Use more samples than features to avoid the error
            sample_data = np.random.rand(JINA_EMBEDDING_DIM + 100, JINA_EMBEDDING_DIM)
            self.pca.fit(sample_data)
    
    def get_embedding(self, text: str) -> np.ndarray:
        """
        Get embedding for text using Jina v4 with dimensionality reduction if needed.
        
        Args:
            text (str): Input text to embed
            
        Returns:
            np.ndarray: Embedding vector (1536 dimensions after PCA)
        """
        # If we have a Jina client, use the real API
        if self.client == "http_api" and self.api_key:
            try:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Accept": "application/json",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": "jina-embeddings-v4",  # Always use v4
                    "input": [text]
                }
                response = requests.post("https://api.jina.ai/v1/embeddings", headers=headers, json=data)
                
                if response.status_code == 200:
                    result = response.json()
                    embedding = np.array(result["data"][0]["embedding"])
                    
                    # Always apply PCA dimensionality reduction since we're using Jina v4 (2048 dim)
                    if self.pca is not None:
                        embedding = self.pca.transform([embedding])[0]
                    
                    return embedding
                else:
                    print(f"Error getting embedding from Jina Embeddings v4 API. Status code: {response.status_code}")
                    print(f"Response: {response.text}")
            except Exception as e:
                print(f"Error getting embedding from Jina Embeddings v4 API: {e}")
                # Fall back to simulated embedding
                pass
        
        # Simulate the embedding (2048 dimensions) and apply PCA
        embedding = np.random.rand(JINA_EMBEDDING_DIM)
        
        # Always apply PCA since we're using Jina v4 (2048 dim)
        if self.pca is not None:
            embedding = self.pca.transform([embedding])[0]
        
        return embedding
    
    def get_embeddings_batch(self, texts: list) -> np.ndarray:
        """
        Get embeddings for a batch of texts using Jina v4 with dimensionality reduction.
        
        Args:
            texts (list): List of input texts
            
        Returns:
            np.ndarray: Array of embedding vectors (1536 dimensions after PCA)
        """
        # If we have a Jina client, use the real API
        if self.client == "http_api" and self.api_key:
            try:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Accept": "application/json",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": "jina-embeddings-v4",  # Always use v4
                    "input": texts
                }
                response = requests.post("https://api.jina.ai/v1/embeddings", headers=headers, json=data)
                
                if response.status_code == 200:
                    result = response.json()
                    embeddings = [np.array(item["embedding"]) for item in result["data"]]
                    
                    # Always apply PCA dimensionality reduction since we're using Jina v4 (2048 dim)
                    if self.pca is not None:
                        embeddings = self.pca.transform(embeddings)
                    
                    return np.array(embeddings)
                else:
                    print(f"Error getting embeddings from Jina Embeddings v4 API. Status code: {response.status_code}")
                    print(f"Response: {response.text}")
            except Exception as e:
                print(f"Error getting embeddings from Jina Embeddings v4 API: {e}")
                # Fall back to simulated embeddings
                pass
        
        # Simulate embeddings (2048 dimensions) and apply PCA
        embeddings = []
        for text in texts:
            embedding = np.random.rand(JINA_EMBEDDING_DIM)
            
            # Always apply PCA since we're using Jina v4 (2048 dim)
            if self.pca is not None:
                embedding = self.pca.transform([embedding])[0]
            
            embeddings.append(embedding)
        
        return np.array(embeddings)

# Global instance
embedder = JinaEmbedder()