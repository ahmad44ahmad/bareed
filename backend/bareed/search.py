"""FTS5 search query builder with BM25 ranking."""

import sqlite3
from .arabic import normalize_arabic


def build_fts_query(q: str) -> str:
    """Build an FTS5 MATCH query from user input.

    Normalizes Arabic, wraps terms in quotes for phrase safety,
    and joins with AND for multi-term queries.
    """
    normalized = normalize_arabic(q)
    terms = normalized.split()
    if not terms:
        return ""
    # Each term gets a wildcard suffix for prefix matching
    fts_terms = [f'"{t}"*' for t in terms]
    return " AND ".join(fts_terms)


def search_emails(
    conn: sqlite3.Connection,
    *,
    q: str | None = None,
    page: int = 1,
    per_page: int = 20,
    date_from: str | None = None,
    date_to: str | None = None,
    sender: str | None = None,
    label: str | None = None,
    has_attachments: bool | None = None,
) -> tuple[list[dict], int]:
    """Search emails with FTS5 and optional filters.

    Returns (results, total_count).
    """
    use_fts = bool(q and q.strip())
    params: list = []
    where_clauses: list[str] = []

    if use_fts:
        fts_query = build_fts_query(q)
        if not fts_query:
            use_fts = False

    # Build filter conditions
    if date_from:
        where_clauses.append("e.date_sent >= ?")
        params.append(date_from)
    if date_to:
        where_clauses.append("e.date_sent <= ?")
        params.append(date_to)
    if sender:
        where_clauses.append("(e.sender_email LIKE ? OR e.sender_name LIKE ?)")
        params.append(f"%{sender}%")
        params.append(f"%{sender}%")
    if has_attachments is not None:
        where_clauses.append("e.has_attachments = ?")
        params.append(1 if has_attachments else 0)
    if label:
        where_clauses.append("e.id IN (SELECT el.email_id FROM email_labels el JOIN labels l ON el.label_id = l.id WHERE l.name = ?)")
        params.append(label)

    where_sql = ""
    if where_clauses:
        where_sql = "AND " + " AND ".join(where_clauses)

    offset = (page - 1) * per_page

    if use_fts:
        # FTS5 search with BM25 ranking and snippet highlights
        count_sql = f"""
            SELECT COUNT(*) FROM emails_fts f
            JOIN emails e ON e.id = f.rowid
            WHERE emails_fts MATCH ? {where_sql}
        """
        count_params = [fts_query] + params
        total = conn.execute(count_sql, count_params).fetchone()[0]

        results_sql = f"""
            SELECT e.id, e.message_id, e.subject, e.sender_name, e.sender_email,
                   e.date_sent, e.gmail_labels, e.has_attachments, e.attachment_count,
                   snippet(emails_fts, 1, '<mark>', '</mark>', '...', 40) as snippet
            FROM emails_fts f
            JOIN emails e ON e.id = f.rowid
            WHERE emails_fts MATCH ? {where_sql}
            ORDER BY bm25(emails_fts, 5.0, 1.0, 2.0, 2.0)
            LIMIT ? OFFSET ?
        """
        results_params = [fts_query] + params + [per_page, offset]
    else:
        # No search query — browse mode, sorted by date
        count_sql = f"SELECT COUNT(*) FROM emails e WHERE 1=1 {where_sql}"
        total = conn.execute(count_sql, params).fetchone()[0]

        results_sql = f"""
            SELECT e.id, e.message_id, e.subject, e.sender_name, e.sender_email,
                   e.date_sent, e.gmail_labels, e.has_attachments, e.attachment_count,
                   NULL as snippet
            FROM emails e
            WHERE 1=1 {where_sql}
            ORDER BY e.date_timestamp DESC
            LIMIT ? OFFSET ?
        """
        results_params = params + [per_page, offset]

    rows = conn.execute(results_sql, results_params).fetchall()
    results = [dict(row) for row in rows]

    return results, total
