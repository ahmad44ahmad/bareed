"""Streaming MBOX parser — avoids OOM on large files by reading line-by-line."""

import email
import email.message
import email.utils
import email.header
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from typing import BinaryIO, Generator

import chardet
from dateutil import parser as dateparser

from .arabic import normalize_arabic
from .attachments import save_attachment
from .config import BATCH_SIZE, PROGRESS_INTERVAL

# Matches the MBOX "From " separator line
_FROM_LINE = re.compile(rb'^From .+ \d{4}$|^From .+ [+-]\d{4}$')


def decode_header_value(raw: str | None) -> str:
    """Decode RFC 2047 encoded header values."""
    if not raw:
        return ""
    parts = email.header.decode_header(raw)
    decoded = []
    for data, charset in parts:
        if isinstance(data, bytes):
            charset = charset or "utf-8"
            try:
                decoded.append(data.decode(charset, errors="replace"))
            except (LookupError, UnicodeDecodeError):
                decoded.append(data.decode("utf-8", errors="replace"))
        else:
            decoded.append(data)
    return " ".join(decoded)


def decode_payload(part: email.message.Message) -> str:
    """Decode an email part's payload, handling various encodings."""
    payload = part.get_payload(decode=True)
    if payload is None:
        return ""

    charset = part.get_content_charset()
    if charset:
        try:
            return payload.decode(charset, errors="replace")
        except (LookupError, UnicodeDecodeError):
            pass

    # Try chardet detection
    detected = chardet.detect(payload[:4096])
    enc = detected.get("encoding", "utf-8") or "utf-8"
    try:
        return payload.decode(enc, errors="replace")
    except (LookupError, UnicodeDecodeError):
        return payload.decode("utf-8", errors="replace")


def extract_body(msg: email.message.Message) -> tuple[str, str]:
    """Extract plain text and HTML body from a message."""
    text_parts = []
    html_parts = []

    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            disp = str(part.get("Content-Disposition", ""))
            if "attachment" in disp:
                continue
            if ct == "text/plain":
                text_parts.append(decode_payload(part))
            elif ct == "text/html":
                html_parts.append(decode_payload(part))
    else:
        ct = msg.get_content_type()
        if ct == "text/plain":
            text_parts.append(decode_payload(msg))
        elif ct == "text/html":
            html_parts.append(decode_payload(msg))

    return "\n".join(text_parts), "\n".join(html_parts)


def extract_attachments(msg: email.message.Message, email_id: int) -> list[dict]:
    """Extract and save attachments from a message."""
    results = []
    if not msg.is_multipart():
        return results

    for part in msg.walk():
        disp = str(part.get("Content-Disposition", ""))
        if "attachment" not in disp and part.get_content_maintype() not in ("application", "image", "audio", "video"):
            continue
        if part.get_content_type() in ("text/plain", "text/html") and "attachment" not in disp:
            continue

        filename = part.get_filename()
        if filename:
            filename = decode_header_value(filename)
        else:
            ext = part.get_content_type().split("/")[-1]
            filename = f"attachment.{ext}"

        payload = part.get_payload(decode=True)
        if not payload:
            continue

        content_type = part.get_content_type()
        file_path, size, extracted_text = save_attachment(email_id, filename, content_type, payload)
        results.append({
            "filename": filename,
            "content_type": content_type,
            "size": size,
            "file_path": file_path,
            "extracted_text": extracted_text,
        })

    return results


def parse_recipients(msg: email.message.Message) -> str:
    """Parse To, Cc, Bcc into a JSON array."""
    recipients = []
    for header in ("To", "Cc", "Bcc"):
        raw = msg.get(header)
        if raw:
            decoded = decode_header_value(raw)
            # Split on commas, respecting quoted strings
            for addr in email.utils.getaddresses([decoded]):
                recipients.append({"name": addr[0], "email": addr[1], "type": header.lower()})
    return json.dumps(recipients, ensure_ascii=False)


def parse_date(msg: email.message.Message) -> tuple[str | None, int | None]:
    """Parse the Date header into ISO 8601 string and Unix timestamp."""
    raw = msg.get("Date")
    if not raw:
        return None, None
    try:
        dt = dateparser.parse(raw, fuzzy=True)
        if dt:
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.isoformat(), int(dt.timestamp())
    except (ValueError, OverflowError):
        pass
    return None, None


def parse_gmail_labels(msg: email.message.Message) -> str:
    """Extract X-Gmail-Labels header."""
    raw = msg.get("X-Gmail-Labels", "")
    return decode_header_value(raw) if raw else ""


def generate_thread_id(msg: email.message.Message) -> str:
    """Generate a thread ID from References/In-Reply-To or Message-ID."""
    refs = msg.get("References", "")
    if refs:
        # First reference is the thread root
        first_ref = refs.strip().split()[0]
        return hashlib.md5(first_ref.encode()).hexdigest()[:16]
    in_reply_to = msg.get("In-Reply-To", "")
    if in_reply_to:
        return hashlib.md5(in_reply_to.strip().encode()).hexdigest()[:16]
    mid = msg.get("Message-ID", "")
    if mid:
        return hashlib.md5(mid.strip().encode()).hexdigest()[:16]
    return ""


def stream_mbox_messages(fp: BinaryIO) -> Generator[bytes, None, None]:
    """Stream raw messages from an MBOX file, yielding one at a time."""
    current: list[bytes] = []

    for line in fp:
        if line.startswith(b"From ") and current:
            # Check if this looks like an MBOX separator
            # It should start with "From " and the previous message should end
            yield b"".join(current)
            current = [line]
        else:
            current.append(line)

    if current:
        yield b"".join(current)


def process_labels(conn: sqlite3.Connection, email_id: int, labels_str: str):
    """Insert labels and link them to the email."""
    if not labels_str:
        return
    labels = [l.strip() for l in labels_str.split(",") if l.strip()]
    for label_name in labels:
        # Determine parent (e.g., "Category/Forums" → parent="Category")
        parent = None
        if "/" in label_name:
            parent = label_name.rsplit("/", 1)[0]

        conn.execute(
            "INSERT OR IGNORE INTO labels (name, parent_name, email_count) VALUES (?, ?, 0)",
            (label_name, parent)
        )
        conn.execute(
            "UPDATE labels SET email_count = email_count + 1 WHERE name = ?",
            (label_name,)
        )
        label_id = conn.execute("SELECT id FROM labels WHERE name = ?", (label_name,)).fetchone()[0]
        conn.execute(
            "INSERT OR IGNORE INTO email_labels (email_id, label_id) VALUES (?, ?)",
            (email_id, label_id)
        )


def parse_mbox_stream(fp: BinaryIO, conn: sqlite3.Connection, *, save_attachments: bool = True) -> int:
    """Parse all messages from an MBOX stream into the database.

    Returns the total number of emails inserted.
    """
    count = 0
    batch: list[tuple] = []

    for raw_msg in stream_mbox_messages(fp):
        try:
            msg = email.message_from_bytes(raw_msg)
        except Exception:
            continue

        message_id = msg.get("Message-ID", "").strip()
        if not message_id:
            continue

        # Skip duplicates
        existing = conn.execute("SELECT 1 FROM emails WHERE message_id = ?", (message_id,)).fetchone()
        if existing:
            continue

        subject = decode_header_value(msg.get("Subject"))
        sender_name, sender_email_addr = email.utils.parseaddr(decode_header_value(msg.get("From", "")))
        recipients = parse_recipients(msg)
        date_sent, date_timestamp = parse_date(msg)
        body_text, body_html = extract_body(msg)
        gmail_labels = parse_gmail_labels(msg)
        in_reply_to = msg.get("In-Reply-To", "").strip()
        thread_id = generate_thread_id(msg)

        subject_normalized = normalize_arabic(subject)
        body_text_normalized = normalize_arabic(body_text[:50000])  # Cap normalization

        # Count attachments before saving
        att_count = 0
        if msg.is_multipart():
            for part in msg.walk():
                disp = str(part.get("Content-Disposition", ""))
                if "attachment" in disp:
                    att_count += 1

        cursor = conn.execute(
            """INSERT INTO emails (
                message_id, in_reply_to, thread_id, gmail_labels,
                sender_name, sender_email, recipients,
                date_sent, date_timestamp,
                subject, body_text, body_html,
                subject_normalized, body_text_normalized,
                has_attachments, attachment_count
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                message_id, in_reply_to, thread_id, gmail_labels,
                sender_name, sender_email_addr, recipients,
                date_sent, date_timestamp,
                subject, body_text, body_html,
                subject_normalized, body_text_normalized,
                1 if att_count > 0 else 0, att_count,
            )
        )
        email_id = cursor.lastrowid

        # Process labels
        process_labels(conn, email_id, gmail_labels)

        # Save attachments
        if save_attachments and att_count > 0:
            att_records = extract_attachments(msg, email_id)
            for att in att_records:
                conn.execute(
                    """INSERT INTO attachments (email_id, filename, content_type, size, file_path, extracted_text)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (email_id, att["filename"], att["content_type"], att["size"], att["file_path"], att["extracted_text"])
                )

        count += 1

        if count % BATCH_SIZE == 0:
            conn.commit()

        if count % PROGRESS_INTERVAL == 0:
            print(f"  Parsed {count:,} emails...")

    conn.commit()
    return count
