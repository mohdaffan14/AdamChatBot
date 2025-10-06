#!/usr/bin/env python3
"""
Script to validate environment configuration for the AI Chatbot.
"""

import os
from dotenv import load_dotenv
import sys

def validate_env():
    """Validate that the environment is properly configured."""
    print("🔍 Validating environment configuration...")
    
    # Load environment variables
    load_dotenv()
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("   Please copy .env.example to .env and add your credentials")
        return False
    
    # Check Gemini API Key (changed from Anthropic)
    gemini_key = os.getenv('GEMINI_API_KEY')
    if not gemini_key:
        print("❌ GEMINI_API_KEY not found in .env")
        print("   Please add your Gemini API key to .env")
        return False
    elif gemini_key == 'your_gemini_api_key_here':
        print("❌ GEMINI_API_KEY is still the placeholder value")
        print("   Please replace 'your_gemini_api_key_here' with your actual API key")
        return False
    
    # Check Jina API Key
    jina_key = os.getenv('JINA_API_KEY')
    if not jina_key:
        print("❌ JINA_API_KEY not found in .env")
        print("   Please add your Jina API key to .env")
        return False
    elif jina_key == 'your_jina_api_key_here':
        print("❌ JINA_API_KEY is still the placeholder value")
        print("   Please replace 'your_jina_api_key_here' with your actual API key")
        return False
    
    # Check Supabase URL
    supabase_url = os.getenv('SUPABASE_URL')
    if not supabase_url:
        print("❌ SUPABASE_URL not found in .env")
        print("   Please add your Supabase URL to .env")
        return False
    elif supabase_url == 'your_supabase_project_url':
        print("❌ SUPABASE_URL is still the placeholder value")
        print("   Please replace 'your_supabase_project_url' with your actual Supabase URL")
        return False
    elif not supabase_url.startswith('https://'):
        print("❌ SUPABASE_URL must start with 'https://'")
        return False
    elif len(supabase_url) < 20:
        print("❌ SUPABASE_URL seems too short to be valid")
        return False
    
    # Check Supabase Key
    supabase_key = os.getenv('SUPABASE_KEY')
    if not supabase_key:
        print("❌ SUPABASE_KEY not found in .env")
        print("   Please add your Supabase key to .env")
        return False
    elif supabase_key == 'your_supabase_project_key':
        print("❌ SUPABASE_KEY is still the placeholder value")
        print("   Please replace 'your_supabase_project_key' with your actual Supabase key")
        return False
    elif not supabase_key.startswith('eyJ'):
        print("⚠️  SUPABASE_KEY doesn't look like a valid JWT token")
        print("   Supabase keys typically start with 'eyJ'")
    
    print("✅ Environment configuration looks good!")
    return True

def main():
    """Main validation function."""
    print("=" * 50)
    print("AI Chatbot Environment Validation")
    print("=" * 50)
    
    if validate_env():
        print("\n🎉 Your environment is properly configured!")
        print("\nYou can now run the application with:")
        print("  streamlit run src/main.py")
    else:
        print("\n⚠️  Please fix the issues above before running the application.")
        print("\nFor detailed setup instructions, see GETTING_STARTED.md")

if __name__ == "__main__":
    sys.exit(main())