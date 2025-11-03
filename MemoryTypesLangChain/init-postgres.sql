-- Initialize PostgreSQL database for LangChain memory storage
-- This script creates the necessary tables for PostgresChatMessageHistory

-- Create message_store table
CREATE TABLE IF NOT EXISTS message_store (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    message_type VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    additional_kwargs JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_message_store_session_id
    ON message_store(session_id);

CREATE INDEX IF NOT EXISTS idx_message_store_created_at
    ON message_store(created_at);

CREATE INDEX IF NOT EXISTS idx_message_store_session_created
    ON message_store(session_id, created_at);

-- Create updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_message_store_updated_at
    BEFORE UPDATE ON message_store
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Create a view for message analytics
CREATE OR REPLACE VIEW message_analytics AS
SELECT
    session_id,
    COUNT(*) as total_messages,
    COUNT(CASE WHEN message_type = 'human' THEN 1 END) as user_messages,
    COUNT(CASE WHEN message_type = 'ai' THEN 1 END) as ai_messages,
    MIN(created_at) as first_message_at,
    MAX(created_at) as last_message_at,
    MAX(created_at) - MIN(created_at) as conversation_duration
FROM message_store
GROUP BY session_id;

-- Grant permissions (if using specific user)
-- GRANT ALL PRIVILEGES ON TABLE message_store TO langchain;
-- GRANT ALL PRIVILEGES ON SEQUENCE message_store_id_seq TO langchain;

-- Insert some sample data for testing (optional)
INSERT INTO message_store (session_id, message_type, content) VALUES
    ('demo-session', 'human', 'Hello, how are you?'),
    ('demo-session', 'ai', 'I am doing well, thank you for asking!'),
    ('demo-session', 'human', 'What can you help me with?'),
    ('demo-session', 'ai', 'I can help with various tasks including answering questions, providing information, and assisting with problem-solving.');

-- Output confirmation
SELECT 'PostgreSQL initialization complete!' as status;
SELECT 'Tables created: message_store' as info;
SELECT 'Sample session: demo-session' as example;
