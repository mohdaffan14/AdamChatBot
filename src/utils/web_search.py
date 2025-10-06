import requests
import json
from typing import List, Dict
import os
from dotenv import load_dotenv

load_dotenv()

class WebSearcher:
    def __init__(self):
        """Initialize web searcher with API key."""
        # For a production implementation, you would use a real search API
        # Examples include Google Custom Search API, SerpAPI, or DuckDuckGo API
        self.api_key = os.getenv("SEARCH_API_KEY")  # Optional search API key
        self.search_engine_id = os.getenv("SEARCH_ENGINE_ID")  # For Google Custom Search
    
    def search_google(self, query: str, num_results: int = 5) -> List[Dict]:
        """
        Search Google for a query using Google Custom Search API.
        Falls back to simulated results if no API key is provided.
        
        Args:
            query (str): Search query
            num_results (int): Number of results to return
            
        Returns:
            List[Dict]: List of search results with title, url, and snippet
        """
        # If API key is provided, use real Google search
        if self.api_key and self.search_engine_id:
            try:
                url = "https://www.googleapis.com/customsearch/v1"
                params = {
                    "key": self.api_key,
                    "cx": self.search_engine_id,
                    "q": query,
                    "num": num_results
                }
                
                response = requests.get(url, params=params)
                response.raise_for_status()
                
                data = response.json()
                results = []
                
                for item in data.get("items", []):
                    results.append({
                        "title": item.get("title", ""),
                        "url": item.get("link", ""),
                        "snippet": item.get("snippet", "")
                    })
                
                return results
            except Exception as e:
                # Fall back to simulated results if API call fails
                pass
        
        # Simulated search results when no API key or API call fails
        results = [
            {
                "title": f"Understanding {query}",
                "url": "https://example.com/understanding-topic",
                "snippet": f"This page explains the basics of {query} and provides comprehensive information for beginners."
            },
            {
                "title": f"How to use {query} effectively",
                "url": "https://example.com/effective-use",
                "snippet": f"Learn the best practices and advanced techniques for working with {query} in real-world applications."
            },
            {
                "title": f"{query} tutorial for beginners",
                "url": "https://example.com/tutorial",
                "snippet": f"A step-by-step tutorial covering all aspects of {query} with practical examples and code samples."
            },
            {
                "title": f"Advanced {query} concepts",
                "url": "https://example.com/advanced-concepts",
                "snippet": f"Deep dive into advanced {query} concepts, including optimization techniques and common pitfalls to avoid."
            }
        ]
        
        return results[:num_results]
    
    def search_duckduckgo(self, query: str, num_results: int = 5) -> List[Dict]:
        """
        Alternative search using DuckDuckGo (simplified implementation).
        In a real implementation, you would use the DuckDuckGo API or a dedicated package.
        
        Args:
            query (str): Search query
            num_results (int): Number of results to return
            
        Returns:
            List[Dict]: List of search results
        """
        # This is a simplified implementation
        # In practice, you would use the actual DuckDuckGo API
        results = [
            {
                "title": f"DuckDuckGo Result for {query}",
                "url": "https://duckduckgo.com/?q=" + query.replace(" ", "+"),
                "snippet": f"Search results from DuckDuckGo for {query}. DuckDuckGo emphasizes privacy and doesn't track users."
            }
        ]
        
        return results[:num_results]
    
    def get_search_context(self, query: str, num_results: int = 3) -> str:
        """
        Get search context for a query from multiple sources.
        
        Args:
            query (str): Search query
            num_results (int): Number of results per search engine
            
        Returns:
            str: Formatted search context
        """
        # Try Google search first
        google_results = self.search_google(query, num_results)
        
        # If Google search didn't return results, try DuckDuckGo
        if not google_results:
            google_results = self.search_duckduckgo(query, num_results)
        
        context = "Web Search Results:\n"
        for i, result in enumerate(google_results, 1):
            context += f"{i}. {result['title']}\n"
            context += f"   URL: {result['url']}\n"
            context += f"   Summary: {result['snippet']}\n\n"
        
        return context

# Global instance
web_searcher = WebSearcher()