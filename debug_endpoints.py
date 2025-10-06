#!/usr/bin/env python3
"""
Debug script to test each endpoint individually.
"""

import sys
import os

# Add the parent directory to the Python path to enable imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_endpoint_import(endpoint_name, import_path):
    """Test importing a specific endpoint."""
    print(f"Testing {endpoint_name} endpoint...")
    try:
        __import__(import_path)
        print(f"✅ {endpoint_name} endpoint imported successfully")
        return True
    except Exception as e:
        print(f"❌ {endpoint_name} endpoint failed: {e}")
        return False

def main():
    """Test all endpoints."""
    print("=" * 50)
    print("Debugging API Endpoints")
    print("=" * 50)
    
    endpoints = [
        ("Keys", "src.api.endpoints.keys"),
        ("Files", "src.api.endpoints.files"),
        ("Config", "src.api.endpoints.config"),
        ("RAG", "src.api.endpoints.rag"),
        ("Project Keys", "src.api.endpoints.project_keys")
    ]
    
    results = []
    for name, path in endpoints:
        try:
            result = test_endpoint_import(name, path)
            results.append(result)
        except Exception as e:
            print(f"❌ {name} endpoint failed with exception: {e}")
            results.append(False)
        print()
    
    print("=" * 50)
    print("Endpoint Import Results:")
    print("=" * 50)
    
    for (name, _), result in zip(endpoints, results):
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name}: {status}")
    
    all_passed = all(results)
    print()
    if all_passed:
        print("🎉 All endpoints imported successfully!")
    else:
        print("⚠️  Some endpoints failed to import.")
    
    return all_passed

if __name__ == "__main__":
    main()