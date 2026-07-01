CREATE TABLE IF NOT EXISTS indexed_symbols (
    symbol_id TEXT PRIMARY KEY,
    content_hash TEXT NOT NULL,

    symbol_type TEXT NOT NULL,
    qualified_name TEXT NOT NULL,
    file_path TEXT NOT NULL,

    start_line INTEGER NOT NULL,
    end_line INTEGER NOT NULL,

    source_code TEXT NOT NULL,

    embedding VECTOR(768) NOT NULL,
    embedding_model TEXT NOT NULL,

    indexed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Lookup all symbols belonging to a file
CREATE INDEX idx_indexed_symbols_file_path
ON indexed_symbols(file_path);

-- Lookup by qualified name
CREATE INDEX idx_indexed_symbols_qualified_name
ON indexed_symbols(qualified_name);

-- Vector similarity search
CREATE INDEX idx_indexed_symbols_embedding
ON indexed_symbols
USING hnsw (embedding vector_cosine_ops);

CREATE TABLE indexed_files (
    file_path TEXT PRIMARY KEY,
    file_hash CHAR(64) NOT NULL,
    indexed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    perser_version VARCHAR(20) NOT NULL
)