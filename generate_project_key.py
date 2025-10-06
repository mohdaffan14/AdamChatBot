#!/usr/bin/env python3
"""
Script to generate a project API key and optionally save it to a file.
This demonstrates the proper way to create and use project API keys.
"""

import requests
import json
import os
from datetime import datetime

def generate_project_key(name="Default Project Key", expires_in_days=None):
    """
    Generate a project API key using the backend API.
    
    Args:
        name (str): Name for the project key
        expires_in_days (int, optional): Number of days until expiration
        
    Returns:
        dict: Response from the API containing the key information
    """
    # API endpoint (adjust port as needed)
    url = "http://localhost:8081/project-keys/"
    
    # Request payload
    payload = {"name": name}
    if expires_in_days:
        payload["expires_in_days"] = expires_in_days
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the backend server.")
        print("Please make sure the server is running on port 8081.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error creating project key: {e}")
        return None

def save_key_to_file(key_data, filename="my_project_key.txt"):
    """
    Save project key information to a file.
    
    Args:
        key_data (dict): Key information from the API
        filename (str): Name of the file to save to
    """
    if not key_data:
        return
    
    try:
        with open(filename, 'w') as f:
            f.write(f"# Project API Key - Generated on {datetime.now().isoformat()}\n")
            f.write(f"PROJECT_KEY_NAME={key_data['name']}\n")
            f.write(f"PROJECT_KEY_ID={key_data['key_id']}\n")
            f.write(f"PROJECT_API_KEY={key_data['key']}\n")
            f.write(f"PROJECT_KEY_CREATED={key_data['created_at']}\n")
            if key_data['expires_at']:
                f.write(f"PROJECT_KEY_EXPIRES={key_data['expires_at']}\n")
            else:
                f.write("PROJECT_KEY_EXPIRES=Never\n")
        
        print(f"Project key saved to {filename}")
        print("WARNING: Keep this file secure as it contains your API key!")
    except Exception as e:
        print(f"Error saving key to file: {e}")

def main():
    """Main function to generate and save a project API key."""
    print("Project API Key Generator")
    print("=" * 30)
    
    # Get key name from user
    name = input("Enter a name for your project key (or press Enter for 'Default Project Key'): ").strip()
    if not name:
        name = "Default Project Key"
    
    # Ask about expiration
    expires_input = input("Enter expiration in days (or press Enter for no expiration): ").strip()
    expires_in_days = int(expires_input) if expires_input.isdigit() else None
    
    print(f"\nGenerating project key: {name}")
    if expires_in_days:
        print(f"Expires in: {expires_in_days} days")
    else:
        print("No expiration (permanent key)")
    
    # Generate the key
    key_data = generate_project_key(name, expires_in_days)
    
    if key_data:
        print("\nProject key generated successfully!")
        print(f"Name: {key_data['name']}")
        print(f"Key ID: {key_data['key_id']}")
        print(f"Created: {key_data['created_at']}")
        if key_data['expires_at']:
            print(f"Expires: {key_data['expires_at']}")
        else:
            print("Expires: Never")
        
        # Show the full key (only time it will be displayed)
        print(f"\nYour API Key (keep this secure!):")
        print(key_data['key'])
        
        # Ask if user wants to save to file
        save_choice = input("\nDo you want to save this key to a file? (y/N): ").strip().lower()
        if save_choice in ['y', 'yes']:
            filename = input("Enter filename (or press Enter for 'my_project_key.txt'): ").strip()
            if not filename:
                filename = "my_project_key.txt"
            save_key_to_file(key_data, filename)
        
        print("\nTo use this key with Postman:")
        print("1. Import the project_api_keys_postman_collection.json file")
        print("2. Set the {{api_key}} variable to your full key above")
        print("3. Set the {{key_id}} variable to your key ID for key management operations")
    else:
        print("\nFailed to generate project key. Please check that the backend server is running.")

if __name__ == "__main__":
    main()