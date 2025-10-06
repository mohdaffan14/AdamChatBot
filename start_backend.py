#!/usr/bin/env python3
"""
Startup script for the FastAPI backend server.
This script starts the backend API server that provides advanced features.
"""

import uvicorn
import sys
import os
import argparse

def main():
    """Start the FastAPI backend server."""
    parser = argparse.ArgumentParser(description="AI Chatbot Backend API Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to (default: 8000)")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload on code changes")
    parser.add_argument("--workers", type=int, default=1, help="Number of worker processes (default: 1)")
    
    args = parser.parse_args()
    
    print("🚀 Starting AI Chatbot Backend API Server...")
    print(f"📡 Host: {args.host}")
    print(f"🚪 Port: {args.port}")
    print(f"🔄 Auto-reload: {'Enabled' if args.reload else 'Disabled'}")
    print(f"👷 Workers: {args.workers}")
    print("📝 API Documentation will be available at http://localhost:8000/docs")
    print("⏹️  Press CTRL+C to stop the server")
    
    try:
        # Start the FastAPI server
        uvicorn.run(
            "src.api.main:app",
            host=args.host,
            port=args.port,
            reload=args.reload,
            reload_dirs=["src/api"] if args.reload else None,
            workers=args.workers,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()