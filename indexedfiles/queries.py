_GET_INDEXED_FILES = """
SELECT 
    file_path,
    file_hash,
    indexed_at,
    parser_version
FROM indexed_files
WHERE file_path = $1;
"""

_GET_ALL_INDEXED_FILES = """
SELECT
    file_path,
    file_hash,
    indexed_at,
    parser_version
FROM indexed_files;
"""

_INSERT_INDEXED_FILES = """
INSERT INTO indexed_files(
    file_path,
    file_hash,
    parser_version
)
VALUES (
    $1,
    $2,
    $3,
)
ON CONFLICT (file_path)
DO UPDATE;
"""

_BATCH_INSERT_INDEXED_FILES = """
INSERT INTO indexed_files(
    file_path,
    file_hash,
    parser_version
)
VALUES (%s,%s,%s)
ON CONFLICT (file_path)
DO UPDATE
SET
    file_hash = EXCLUDED.file_hash,
    indexed_at = NOW(),
    parser_version = EXCLUDED.parser_version;
"""

_DELETE_REMOVED_INDEXED_FILES = """
DELETE FROM indexed_files
WHERE file_path = ANY(%s);
"""

_TRUNCATE_INDEXED_FILES = """
TRUNCATE TABLE indexed_files;
"""
