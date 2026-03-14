"""SQLite database setup with FTS5 for Arabic full-text search."""

import sqlite3
from .config import DB_PATH, DATA_DIR

SCHEMA = """
CREATE TABLE IF NOT EXISTS emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id TEXT UNIQUE,
    in_reply_to TEXT,
    thread_id TEXT,
    gmail_labels TEXT,
    sender_name TEXT,
    sender_email TEXT,
    recipients TEXT,
    date_sent TEXT,
    date_timestamp INTEGER,
    subject TEXT,
    body_text TEXT,
    body_html TEXT,
    subject_normalized TEXT,
    body_text_normalized TEXT,
    has_attachments INTEGER DEFAULT 0,
    attachment_count INTEGER DEFAULT 0
);

CREATE VIRTUAL TABLE IF NOT EXISTS emails_fts USING fts5(
    subject_normalized,
    body_text_normalized,
    sender_name,
    sender_email,
    content=emails,
    content_rowid=id,
    tokenize='unicode61 remove_diacritics 2'
);

-- Triggers to keep FTS in sync
CREATE TRIGGER IF NOT EXISTS emails_ai AFTER INSERT ON emails BEGIN
    INSERT INTO emails_fts(rowid, subject_normalized, body_text_normalized, sender_name, sender_email)
    VALUES (new.id, new.subject_normalized, new.body_text_normalized, new.sender_name, new.sender_email);
END;

CREATE TRIGGER IF NOT EXISTS emails_ad AFTER DELETE ON emails BEGIN
    INSERT INTO emails_fts(emails_fts, rowid, subject_normalized, body_text_normalized, sender_name, sender_email)
    VALUES ('delete', old.id, old.subject_normalized, old.body_text_normalized, old.sender_name, old.sender_email);
END;

CREATE TRIGGER IF NOT EXISTS emails_au AFTER UPDATE ON emails BEGIN
    INSERT INTO emails_fts(emails_fts, rowid, subject_normalized, body_text_normalized, sender_name, sender_email)
    VALUES ('delete', old.id, old.subject_normalized, old.body_text_normalized, old.sender_name, old.sender_email);
    INSERT INTO emails_fts(rowid, subject_normalized, body_text_normalized, sender_name, sender_email)
    VALUES (new.id, new.subject_normalized, new.body_text_normalized, new.sender_name, new.sender_email);
END;

CREATE TABLE IF NOT EXISTS labels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    parent_name TEXT,
    email_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS email_labels (
    email_id INTEGER REFERENCES emails(id),
    label_id INTEGER REFERENCES labels(id),
    PRIMARY KEY (email_id, label_id)
);

CREATE TABLE IF NOT EXISTS attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email_id INTEGER REFERENCES emails(id),
    filename TEXT,
    content_type TEXT,
    size INTEGER,
    file_path TEXT,
    extracted_text TEXT
);

CREATE INDEX IF NOT EXISTS idx_emails_date_timestamp ON emails(date_timestamp);
CREATE INDEX IF NOT EXISTS idx_emails_sender_email ON emails(sender_email);
CREATE INDEX IF NOT EXISTS idx_emails_thread_id ON emails(thread_id);
CREATE INDEX IF NOT EXISTS idx_emails_in_reply_to ON emails(in_reply_to);
CREATE INDEX IF NOT EXISTS idx_attachments_email_id ON attachments(email_id);
CREATE INDEX IF NOT EXISTS idx_email_labels_label_id ON email_labels(label_id);
"""


def get_connection() -> sqlite3.Connection:
    """Get a SQLite connection with WAL mode and optimal settings."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=-64000")  # 64MB cache
    conn.execute("PRAGMA foreign_keys=ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> sqlite3.Connection:
    """Initialize the database schema and return a connection."""
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()
    return conn
