_INSERT_SQL = """
INSERT INTO indexed_symbols(
    symbol_id,
    content_hash,
    symbol_type,
    qualified_name,
    file_path,
    start_line,
    end_line,
    source_code,
    embedding,
    embedding_model
)
VALUES (
    %(symbol_id)s,
    %(content_hash)s,
    %(symbol_type)s,
    %(qualified_name)s,
    %(file_path)s,
    %(start_line)s,
    %(end_line)s,
    %(source_code)s,
    %(embedding)s,
    %(embedding_model)s
)
"""

_SEARCH_SQL = """
SELECT
    symbol_id,
    content_hash,
    symbol_type,
    qualified_name,
    file_path,
    start_line,
    end_line,
    source_code,
    embedding,
    embedding_model,
    embedding <=> %s AS distance
FROM indexed_symbols
ORDER BY embedding <=> %s
LIMIT %s;
"""

_GET_BY_PATH = """
SELECT
    symbol_id,
    content_hash,
    symbol_type,
    qualified_name,
    file_path,
    start_line,
    end_line,
    source_code,
    embedding,
    embedding_model
FROM indexed_symbols
WHERE file_path = ANY(%s);
"""

_DELETE_EMBEDDED_DOCUMENTS = """
DELETE FROM indexed_symbols
WHERE file_path = ANY(%s);
"""
