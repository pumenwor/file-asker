# app/database.py

import sqlite3
from pathlib import Path
from uuid import uuid4


# Store the local database in the project root.
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "file_asker.db"


def connect() -> sqlite3.Connection:
    """
    Open a database connection and enable foreign-key enforcement.
    """
    connection = sqlite3.connect(DATABASE_PATH)

    # Enables foreign keys for this connection.
    connection.execute("PRAGMA foreign_keys = ON")

    # Lets us access selected columns by name.
    connection.row_factory = sqlite3.Row

    return connection


def create_tables() -> None:
    """
    Create the application tables if they do not already exist.
    """
    connection = connect()

    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                status TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chunks (
                id TEXT PRIMARY KEY,
                document_id TEXT NOT NULL,
                page_number INTEGER,
                chunk_number INTEGER NOT NULL,
                content TEXT NOT NULL,

                FOREIGN KEY (document_id)
                    REFERENCES documents(id)
                    ON DELETE CASCADE
            );
            """
        )

        connection.commit()
    finally:
        connection.close()


def save_document(
    document_id: str,
    filename: str,
    chunks: list[dict],
) -> None:
    """
    Save one document and all its chunks in a single transaction.
    """
    connection = connect()

    try:
        with connection:
            connection.execute(
                """
                INSERT INTO documents (id, filename, status)
                VALUES (?, ?, ?)
                """,
                (document_id, filename, "ready"),
            )

            for chunk in chunks:
                connection.execute(
                    """
                    INSERT INTO chunks (
                        id,
                        document_id,
                        page_number,
                        chunk_number,
                        content
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        str(uuid4()),
                        document_id,
                        chunk["page_number"],
                        chunk["chunk_number"],
                        chunk["content"],
                    ),
                )
    finally:
        connection.close()


def list_documents() -> list[dict]:
    """
    Return all saved documents.
    """
    connection = connect()

    try:
        rows = connection.execute(
            """
            SELECT id, filename, status
            FROM documents
            ORDER BY rowid DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


def delete_document(document_id: str) -> bool:
    """
    Delete a document.

    Returns True if a document was deleted, otherwise False.
    Related chunks are removed by the foreign-key cascade.
    """
    connection = connect()

    try:
        with connection:
            cursor = connection.execute(
                "DELETE FROM documents WHERE id = ?",
                (document_id,),
            )

            return cursor.rowcount > 0
    finally:
        connection.close()

def get_all_chunks() -> list[dict]:
    """
    Return saved chunks together with their document filenames.
    """
    connection = connect()

    try:
        rows = connection.execute(
            """
            SELECT
                chunks.id,
                chunks.document_id,
                documents.filename AS document_name,
                chunks.page_number,
                chunks.chunk_number,
                chunks.content
            FROM chunks
            JOIN documents
                ON chunks.document_id = documents.id
            WHERE documents.status = ?
            ORDER BY documents.id, chunks.chunk_number
            """,
            ("ready",),
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()