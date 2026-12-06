# Bareed · بريد

Search a Gmail archive in Arabic. Bareed streams the MBOX file inside a Google Takeout zip into a local SQLite database with full-text search, then serves it through a small FastAPI backend and a React front end. Everything runs on your own machine.

## What it does

- Parses the `.mbox` inside a Takeout zip as a stream and saves attachments to disk.
- Indexes messages in SQLite FTS5.
- Normalizes Arabic for search: removes diacritics, unifies alef forms (إ أ آ ٱ → ا), and maps ى to ي and ة to ه.
- Filters by date range, sender, label and attachments, and shows threads and labels.

## Run it

Requirements: Python 3 and Node.js.

1. Install the backend and front end:

```sh
pip install -r backend/requirements.txt
cd frontend && npm install
```

2. Set `MBOX_ZIP_PATH` in `backend/bareed/config.py` to your Takeout zip.
3. Build the index. This writes `data/bareed.db` and `data/attachments/`:

```sh
python3 backend/parse_mbox.py
```

4. Start both servers, then open http://localhost:5174:

```sh
./start.sh
```

## API

| Route | Purpose |
| --- | --- |
| `GET /api/search` | Paginated search with filters (`q`, `date_from`, `date_to`, `sender`, `label`, `has_attachments`) |
| `GET /api/emails/{id}` | One email with its attachment list |
| `GET /api/emails/{id}/thread` | The emails in the same thread, oldest first |
| `GET /api/labels` | Labels by email count |
| `GET /api/attachments/{id}/download` | An attachment file |
| `GET /api/stats` | Totals, date range and top senders |

The backend listens on 127.0.0.1:8000.
