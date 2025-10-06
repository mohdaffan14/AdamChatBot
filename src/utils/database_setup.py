"""
Database schema setup for Supabase.
This file contains information about the database schema.
For the complete schema, see SUPABASE_SCHEMA.sql
"""

# Information about the database schema
DATABASE_INFO = {
    "tables": {
        "document_embeddings": {
            "description": "Stores document text with their embeddings for semantic search",
            "columns": {
                "id": "BIGSERIAL PRIMARY KEY",
                "document_text": "TEXT NOT NULL",
                "embedding": "VECTOR(1536)",
                "created_at": "TIMESTAMPTZ DEFAULT NOW()",
                "source": "TEXT",
                "metadata": "JSONB"
            },
            "indexes": [
                "idx_document_embeddings_embedding ON document_embeddings USING ivfflat (embedding vector_cosine_ops)",
                "idx_document_embeddings_source ON document_embeddings(source)",
                "idx_document_embeddings_created_at ON document_embeddings(created_at)"
            ]
        },
        "chat_history": {
            "description": "Stores conversation history between users and the AI",
            "columns": {
                "id": "BIGSERIAL PRIMARY KEY",
                "user_id": "TEXT",
                "session_id": "TEXT",
                "message": "TEXT NOT NULL",
                "response": "TEXT NOT NULL",
                "message_embedding": "VECTOR(1536)",
                "response_embedding": "VECTOR(1536)",
                "created_at": "TIMESTAMPTZ DEFAULT NOW()"
            },
            "indexes": [
                "idx_chat_history_user_id ON chat_history(user_id)",
                "idx_chat_history_session_id ON chat_history(session_id)",
                "idx_chat_history_created_at ON chat_history(created_at)"
            ]
        },
        "feedback": {
            "description": "Stores user feedback on AI responses",
            "columns": {
                "id": "BIGSERIAL PRIMARY KEY",
                "chat_history_id": "BIGINT REFERENCES chat_history(id)",
                "rating": "INTEGER CHECK (rating >= 1 AND rating <= 5)",
                "comment": "TEXT",
                "created_at": "TIMESTAMPTZ DEFAULT NOW()"
            },
            "indexes": [
                "idx_feedback_chat_history_id ON feedback(chat_history_id)",
                "idx_feedback_created_at ON feedback(created_at)"
            ]
        }
    },
    "functions": {
        "match_documents": {
            "description": "Searches for documents similar to a query embedding",
            "parameters": ["query_embedding VECTOR(1536)", "match_threshold FLOAT", "match_count INT"],
            "returns": "TABLE (id BIGINT, document_text TEXT, source TEXT, metadata JSONB, similarity FLOAT)"
        },
        "search_chat_history": {
            "description": "Searches for similar conversations in chat history",
            "parameters": ["query_embedding VECTOR(1536)", "user_id TEXT", "match_threshold FLOAT", "match_count INT"],
            "returns": "TABLE (id BIGINT, message TEXT, response TEXT, created_at TIMESTAMPTZ, similarity FLOAT)"
        }
    },
    "extensions": [
        "vector"
    ]
}

def get_database_info():
    """Return information about the database schema."""
    return DATABASE_INFO

# Note: For the complete SQL schema, see SUPABASE_SCHEMA.sql
NOTE = """
For the complete database schema including all tables, indexes, functions, 
and security policies, please refer to the SUPABASE_SCHEMA.sql file 
in the project root directory.
"""