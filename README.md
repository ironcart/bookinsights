# BookInsights API

Turn your reading list (stored in Google Sheets) into personalised knowledge, life advice, and action plans - powered by Claude.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/books` | Your full reading list (filter by `format`, `genre`, `status`) |
| GET | `/books/{title}/concepts` | Key concepts Claude knows about that book |
| POST | `/advice` | Life advice drawing from one or several books |
| POST | `/action-plan` | Goal + books -> structured action plan |
| GET | `/recommend?topic=...` | Which books you've read apply to a topic |

All endpoints require `Authorization: Bearer <API_KEY>` header.

---

## Setup

### 1. Google Cloud - Service Account

1. Go to [console.cloud.google.com](https://console.cloud.google.com) and create a new project (e.g. `bookinsights`)
2. Enable the **Google Sheets API** for that project
3. Go to **IAM & Admin -> Service Accounts** -> Create a service account (any name)
4. On the service account, go to **Keys -> Add Key -> JSON** - download the file
5. Save it as `credentials.json` in this project root (it is gitignored)
6. Copy the service account email (looks like `name@project.iam.gserviceaccount.com`)
7. **Share your Google Sheet** with that email (Viewer access is enough)

### 2. Get your Sheet ID

Open your Google Sheet. The URL looks like:
```
https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit
```
Copy the `SHEET_ID_HERE` part.

### 3. Configure environment

```bash
cp .env.example .env
```

Fill in `.env`:
```
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_SHEET_ID=your_sheet_id
GOOGLE_CREDENTIALS_PATH=credentials.json
API_KEY=choose_any_secret_string
SHEET_TAB_NAME=        # leave blank to use first tab
```

### 4. Install and run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

API docs available at `http://localhost:8000/docs`

---

## Example requests

```bash
# List all audiobooks
curl -H "Authorization: Bearer $API_KEY" \
  "http://localhost:8000/books?format=Audiobook"

# Get key concepts for a book
curl -H "Authorization: Bearer $API_KEY" \
  "http://localhost:8000/books/Atomic%20Habits/concepts"

# Get advice from specific books
curl -H "Authorization: Bearer $API_KEY" \
  -X POST "http://localhost:8000/advice" \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I build better morning habits?", "books": ["Atomic Habits", "The Power of Now"]}'

# Create an action plan
curl -H "Authorization: Bearer $API_KEY" \
  -X POST "http://localhost:8000/action-plan" \
  -H "Content-Type: application/json" \
  -d '{"goal": "Launch a side project in 3 months", "timeframe": "3 months"}'

# Find relevant books for a topic
curl -H "Authorization: Bearer $API_KEY" \
  "http://localhost:8000/recommend?topic=focus+and+deep+work"
```

## Sheet format

Expected columns (in any order):

| Column | Description |
|--------|-------------|
| `Started on` | Date you started |
| `Title` | Book/article title |
| `Author` | Author name |
| `Format` | Book, Audiobook, Article, etc. |
| `Genre` | Genre or category |
| `Status` | e.g. Completed, Abandoned, In Progress |
| `Finished on` | Date you finished |
| `Who` | Ignored (legacy column) |
| `Comments` | Your personal notes |
| `Rating` | Your rating |
