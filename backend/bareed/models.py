"""Pydantic models for the Bareed API."""

from pydantic import BaseModel


class EmailSummary(BaseModel):
    id: int
    message_id: str
    subject: str | None
    sender_name: str | None
    sender_email: str | None
    date_sent: str | None
    gmail_labels: str | None
    has_attachments: bool
    attachment_count: int
    snippet: str | None = None  # FTS5 snippet highlight


class EmailDetail(BaseModel):
    id: int
    message_id: str
    in_reply_to: str | None
    thread_id: str | None
    gmail_labels: str | None
    sender_name: str | None
    sender_email: str | None
    recipients: str | None  # JSON array
    date_sent: str | None
    date_timestamp: int | None
    subject: str | None
    body_text: str | None
    body_html: str | None
    has_attachments: bool
    attachment_count: int
    attachments: list["AttachmentInfo"] = []


class AttachmentInfo(BaseModel):
    id: int
    filename: str | None
    content_type: str | None
    size: int | None


class Label(BaseModel):
    id: int
    name: str
    parent_name: str | None
    email_count: int


class SearchResponse(BaseModel):
    results: list[EmailSummary]
    total: int
    page: int
    per_page: int
    has_more: bool


class StatsResponse(BaseModel):
    total_emails: int
    total_attachments: int
    date_range_start: str | None
    date_range_end: str | None
    top_senders: list[dict]
    label_count: int
