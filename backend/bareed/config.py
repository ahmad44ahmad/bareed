from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "bareed.db"
ATTACHMENTS_DIR = DATA_DIR / "attachments"

# Source MBOX zip
MBOX_ZIP_PATH = Path(r"D:\takeout-20260313T090031Z-7-002.zip")

BATCH_SIZE = 500
PROGRESS_INTERVAL = 1000
