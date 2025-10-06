import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

def create_supabase_client() -> Client:
    """Create and return a Supabase client instance."""
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return supabase