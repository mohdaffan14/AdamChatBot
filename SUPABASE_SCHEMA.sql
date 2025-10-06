-- Enable the vector extension for storing embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- Create a table for storing document embeddings
CREATE TABLE IF NOT EXISTS document_embeddings (
    id BIGSERIAL PRIMARY KEY,
    document_text TEXT NOT NULL,
    embedding VECTOR(1536),  -- 1536 dimensions after PCA reduction from Jina v4 (2048 dimensions)
    created_at TIMESTAMPTZ DEFAULT NOW(),
    source TEXT,
    metadata JSONB
);

-- Create a table for storing chat history
CREATE TABLE IF NOT EXISTS chat_history (
    id BIGSERIAL PRIMARY KEY,
    user_id TEXT,
    session_id TEXT,
    message TEXT NOT NULL,
    response TEXT NOT NULL,
    message_embedding VECTOR(1536),  -- Embedding of the user message
    response_embedding VECTOR(1536),  -- Embedding of the bot response
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create a table for storing user feedback
CREATE TABLE IF NOT EXISTS feedback (
    id BIGSERIAL PRIMARY KEY,
    chat_history_id BIGINT REFERENCES chat_history(id),
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_document_embeddings_embedding ON document_embeddings USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_document_embeddings_source ON document_embeddings(source);
CREATE INDEX IF NOT EXISTS idx_document_embeddings_created_at ON document_embeddings(created_at);
CREATE INDEX IF NOT EXISTS idx_chat_history_user_id ON chat_history(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_history_session_id ON chat_history(session_id);
CREATE INDEX IF NOT EXISTS idx_chat_history_created_at ON chat_history(created_at);
CREATE INDEX IF NOT EXISTS idx_feedback_chat_history_id ON feedback(chat_history_id);
CREATE INDEX IF NOT EXISTS idx_feedback_created_at ON feedback(created_at);

-- Create a function to search for similar documents
CREATE OR REPLACE FUNCTION match_documents (
    query_embedding VECTOR(1536),
    match_threshold FLOAT,
    match_count INT
)
RETURNS TABLE (
    id BIGINT,
    document_text TEXT,
    source TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE SQL
AS $$
    SELECT
        document_embeddings.id,
        document_embeddings.document_text,
        document_embeddings.source,
        document_embeddings.metadata,
        1 - (document_embeddings.embedding <=> query_embedding) AS similarity
    FROM document_embeddings
    WHERE 1 - (document_embeddings.embedding <=> query_embedding) > match_threshold
    ORDER BY document_embeddings.embedding <=> query_embedding
    LIMIT match_count;
$$;

-- Create a function to search chat history
CREATE OR REPLACE FUNCTION search_chat_history (
    query_embedding VECTOR(1536),
    user_id TEXT,
    match_threshold FLOAT,
    match_count INT
)
RETURNS TABLE (
    id BIGINT,
    message TEXT,
    response TEXT,
    created_at TIMESTAMPTZ,
    similarity FLOAT
)
LANGUAGE SQL
AS $$
    SELECT
        chat_history.id,
        chat_history.message,
        chat_history.response,
        chat_history.created_at,
        1 - (chat_history.message_embedding <=> query_embedding) AS similarity
    FROM chat_history
    WHERE 1 - (chat_history.message_embedding <=> query_embedding) > match_threshold
      AND chat_history.user_id = $2
    ORDER BY chat_history.message_embedding <=> query_embedding
    LIMIT match_count;
$$;

-- Row Level Security (RLS) policies
-- Enable RLS on tables
ALTER TABLE document_embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE feedback ENABLE ROW LEVEL SECURITY;

-- Create policies for document_embeddings
CREATE POLICY "Users can insert their own embeddings" ON document_embeddings
    FOR INSERT TO authenticated WITH CHECK (true);

CREATE POLICY "Users can read their own embeddings" ON document_embeddings
    FOR SELECT TO authenticated USING (source = 'user_' || auth.uid()::text OR source = 'public');

CREATE POLICY "Users can update their own embeddings" ON document_embeddings
    FOR UPDATE TO authenticated USING (source = 'user_' || auth.uid()::text);

CREATE POLICY "Users can delete their own embeddings" ON document_embeddings
    FOR DELETE TO authenticated USING (source = 'user_' || auth.uid()::text);

-- Create policies for chat_history
CREATE POLICY "Users can insert their own chat history" ON chat_history
    FOR INSERT TO authenticated WITH CHECK (user_id = auth.uid()::text);

CREATE POLICY "Users can read their own chat history" ON chat_history
    FOR SELECT TO authenticated USING (user_id = auth.uid()::text);

CREATE POLICY "Users can update their own chat history" ON chat_history
    FOR UPDATE TO authenticated USING (user_id = auth.uid()::text);

CREATE POLICY "Users can delete their own chat history" ON chat_history
    FOR DELETE TO authenticated USING (user_id = auth.uid()::text);

-- Create policies for feedback
CREATE POLICY "Users can insert feedback for their own chats" ON feedback
    FOR INSERT TO authenticated WITH CHECK (
        EXISTS (
            SELECT 1 FROM chat_history 
            WHERE chat_history.id = feedback.chat_history_id 
            AND chat_history.user_id = auth.uid()::text
        )
    );

CREATE POLICY "Users can read their own feedback" ON feedback
    FOR SELECT TO authenticated USING (
        EXISTS (
            SELECT 1 FROM chat_history 
            WHERE chat_history.id = feedback.chat_history_id 
            AND chat_history.user_id = auth.uid()::text
        )
    );

-- Grant necessary permissions
GRANT USAGE ON SCHEMA public TO authenticated;
GRANT ALL ON TABLE document_embeddings TO authenticated;
GRANT ALL ON TABLE chat_history TO authenticated;
GRANT ALL ON TABLE feedback TO authenticated;
GRANT ALL ON SEQUENCE document_embeddings_id_seq TO authenticated;
GRANT ALL ON SEQUENCE chat_history_id_seq TO authenticated;
GRANT ALL ON SEQUENCE feedback_id_seq TO authenticated;
GRANT EXECUTE ON FUNCTION match_documents TO authenticated;
GRANT EXECUTE ON FUNCTION search_chat_history TO authenticated;

-- Insert sample data for testing
INSERT INTO document_embeddings (document_text, embedding, source, metadata) VALUES
    ('The weather today is sunny with a high of 75°F', 
     ARRAY_FILL(0.1, ARRAY[1536])::VECTOR(1536), 
     'public', 
     '{"category": "weather", "importance": "high"}'),
    ('Python is a high-level programming language known for its simplicity', 
     ARRAY_FILL(0.2, ARRAY[1536])::VECTOR(1536), 
     'public', 
     '{"category": "programming", "importance": "high"}'),
    ('Streamlit is a Python library for creating web applications', 
     ARRAY_FILL(0.3, ARRAY[1536])::VECTOR(1536), 
     'public', 
     '{"category": "programming", "importance": "medium"}'),
    ('Supabase is an open-source Firebase alternative', 
     ARRAY_FILL(0.4, ARRAY[1536])::VECTOR(1536), 
     'public', 
     '{"category": "technology", "importance": "high"}'),
    ('Jina AI provides advanced embedding models for semantic search', 
     ARRAY_FILL(0.5, ARRAY[1536])::VECTOR(1536), 
     'public', 
     '{"category": "AI", "importance": "high"}');