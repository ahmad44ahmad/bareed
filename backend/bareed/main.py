"""FastAPI app — Bareed email archive search API."""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .config import DB_PATH
from .database import get_connection
from .models import (
    AttachmentInfo,
    EmailDetail,
    EmailSummary,
    Label,
    SearchResponse,
    StatsResponse,
)
from .search import search_emails

app = FastAPI(title="Bareed — بريد", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174", "http://127.0.0.1:5174"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    if not DB_PATH.exists():
        raise HTTPException(503, "Database not found. Run parse_mbox.py first.")
    return get_connection()


@app.get("/api/search", response_model=SearchResponse)
def api_search(
    q: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    date_from: str | None = None,
    date_to: str | None = None,
    sender: str | None = None,
    label: str | None = None,
    has_attachments: bool | None = None,
):
    conn = get_db()
    try:
        results, total = search_emails(
            conn, q=q, page=page, per_page=per_page,
            date_from=date_from, date_to=date_to,
            sender=sender, label=label, has_attachments=has_attachments,
        )
        return SearchResponse(
            results=[EmailSummary(**r) for r in results],
            total=total,
            page=page,
            per_page=per_page,
            has_more=(page * per_page) < total,
        )
    finally:
        conn.close()


@app.get("/api/emails/{email_id}", response_model=EmailDetail)
def api_email_detail(email_id: int):
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Email not found")

        attachments = conn.execute(
            "SELECT id, filename, content_type, size FROM attachments WHERE email_id = ?",
            (email_id,)
        ).fetchall()

        data = dict(row)
        data["attachments"] = [AttachmentInfo(**dict(a)) for a in attachments]
        return EmailDetail(**data)
    finally:
        conn.close()


@app.get("/api/emails/{email_id}/thread")
def api_thread(email_id: int):
    conn = get_db()
    try:
        row = conn.execute("SELECT thread_id FROM emails WHERE id = ?", (email_id,)).fetchone()
        if not row or not row["thread_id"]:
            raise HTTPException(404, "Thread not found")

        thread = conn.execute(
            """SELECT id, message_id, subject, sender_name, sender_email,
                      date_sent, has_attachments, attachment_count
               FROM emails WHERE thread_id = ? ORDER BY date_timestamp ASC""",
            (row["thread_id"],)
        ).fetchall()

        return [dict(r) for r in thread]
    finally:
        conn.close()


@app.get("/api/labels", response_model=list[Label])
def api_labels():
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM labels ORDER BY email_count DESC"
        ).fetchall()
        return [Label(**dict(r)) for r in rows]
    finally:
        conn.close()


@app.get("/api/attachments/{attachment_id}/download")
def api_download_attachment(attachment_id: int):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT filename, file_path, content_type FROM attachments WHERE id = ?",
            (attachment_id,)
        ).fetchone()
        if not row:
            raise HTTPException(404, "Attachment not found")

        file_path = Path(row["file_path"])
        if not file_path.exists():
            raise HTTPException(404, "Attachment file missing")

        return FileResponse(
            file_path,
            filename=row["filename"],
            media_type=row["content_type"] or "application/octet-stream",
        )
    finally:
        conn.close()


@app.get("/api/stats", response_model=StatsResponse)
def api_stats():
    conn = get_db()
    try:
        total = conn.execute("SELECT COUNT(*) FROM emails").fetchone()[0]
        total_att = conn.execute("SELECT COUNT(*) FROM attachments").fetchone()[0]

        date_range = conn.execute(
            "SELECT MIN(date_sent), MAX(date_sent) FROM emails WHERE date_sent IS NOT NULL"
        ).fetchone()

        top_senders = conn.execute(
            """SELECT sender_email, sender_name, COUNT(*) as count
               FROM emails WHERE sender_email != ''
               GROUP BY sender_email ORDER BY count DESC LIMIT 20"""
        ).fetchall()

        label_count = conn.execute("SELECT COUNT(*) FROM labels").fetchone()[0]

        return StatsResponse(
            total_emails=total,
            total_attachments=total_att,
            date_range_start=date_range[0] if date_range else None,
            date_range_end=date_range[1] if date_range else None,
            top_senders=[dict(r) for r in top_senders],
            label_count=label_count,
        )
    finally:
        conn.close()
