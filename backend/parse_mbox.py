#!/usr/bin/env python3
"""CLI script: Extract MBOX from Google Takeout zip and parse into SQLite."""

import sys
import time
import zipfile
from pathlib import Path

# Add parent to path for module imports
sys.path.insert(0, str(Path(__file__).resolve().parent))

from bareed.config import MBOX_ZIP_PATH, DB_PATH, DATA_DIR
from bareed.database import init_db


def find_mbox_in_zip(zip_path: Path) -> str | None:
    """Find the .mbox file inside the zip."""
    with zipfile.ZipFile(zip_path) as zf:
        for name in zf.namelist():
            if name.lower().endswith(".mbox"):
                return name
    return None


def main():
    print("=" * 60)
    print("  Bareed (بريد) — Email Archive ETL Pipeline")
    print("=" * 60)

    if not MBOX_ZIP_PATH.exists():
        print(f"\n✗ MBOX zip not found: {MBOX_ZIP_PATH}")
        sys.exit(1)

    print(f"\nSource: {MBOX_ZIP_PATH}")
    print(f"  Size: {MBOX_ZIP_PATH.stat().st_size / (1024**3):.2f} GB")
    print(f"Database: {DB_PATH}")

    # Find MBOX inside zip
    print("\nScanning zip for .mbox file...")
    mbox_name = find_mbox_in_zip(MBOX_ZIP_PATH)
    if not mbox_name:
        print("✗ No .mbox file found in zip")
        sys.exit(1)
    print(f"  Found: {mbox_name}")

    # Initialize database
    print("\nInitializing database...")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = init_db()
    print("  Schema created")

    # Parse MBOX
    print("\nParsing emails (this may take a while)...")
    start = time.time()

    from bareed.parser import parse_mbox_stream

    with zipfile.ZipFile(MBOX_ZIP_PATH) as zf:
        with zf.open(mbox_name) as mbox_fp:
            count = parse_mbox_stream(mbox_fp, conn, save_attachments=True)

    elapsed = time.time() - start
    rate = count / elapsed if elapsed > 0 else 0

    print(f"\n{'=' * 60}")
    print(f"  Done! Parsed {count:,} emails in {elapsed:.1f}s ({rate:.0f} emails/sec)")

    # Print stats
    total_labels = conn.execute("SELECT COUNT(*) FROM labels").fetchone()[0]
    total_att = conn.execute("SELECT COUNT(*) FROM attachments").fetchone()[0]
    db_size = DB_PATH.stat().st_size / (1024 ** 2)

    print(f"  Labels: {total_labels:,}")
    print(f"  Attachments: {total_att:,}")
    print(f"  Database size: {db_size:.1f} MB")
    print(f"{'=' * 60}")

    conn.close()


if __name__ == "__main__":
    main()
