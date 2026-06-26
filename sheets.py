import gspread
from google.oauth2.service_account import Credentials
from typing import Optional
from pydantic import BaseModel

from config import settings

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

COL_STARTED = "Started on"
COL_TITLE = "Title"
COL_AUTHOR = "Author"
COL_FORMAT = "Format"
COL_GENRE = "Genre"
COL_STATUS = "Status"
COL_FINISHED = "Finished on"
COL_COMMENTS = "Comments"
COL_RATING = "Rating"


class Book(BaseModel):
    title: str
    author: str
    format: Optional[str] = None
    genre: Optional[str] = None
    status: Optional[str] = None
    started_on: Optional[str] = None
    finished_on: Optional[str] = None
    comments: Optional[str] = None
    rating: Optional[str] = None


def _get_client() -> gspread.Client:
    creds = Credentials.from_service_account_file(
        settings.google_credentials_path, scopes=SCOPES
    )
    return gspread.authorize(creds)


def _row_to_book(row: dict) -> Optional[Book]:
    title = row.get(COL_TITLE, "").strip()
    if not title:
        return None
    return Book(
        title=title,
        author=row.get(COL_AUTHOR, "").strip(),
        format=row.get(COL_FORMAT, "").strip() or None,
        genre=row.get(COL_GENRE, "").strip() or None,
        status=row.get(COL_STATUS, "").strip() or None,
        started_on=row.get(COL_STARTED, "").strip() or None,
        finished_on=row.get(COL_FINISHED, "").strip() or None,
        comments=row.get(COL_COMMENTS, "").strip() or None,
        rating=row.get(COL_RATING, "").strip() or None,
    )


def get_all_books() -> list[Book]:
    client = _get_client()
    spreadsheet = client.open_by_key(settings.google_sheet_id)
    worksheet = (
        spreadsheet.worksheet(settings.sheet_tab_name)
        if settings.sheet_tab_name
        else spreadsheet.get_worksheet(0)
    )
    rows = worksheet.get_all_records()
    books = [_row_to_book(row) for row in rows]
    return [b for b in books if b is not None]


def find_book(title: str) -> Optional[Book]:
    books = get_all_books()
    title_lower = title.lower()
    for book in books:
        if book.title.lower() == title_lower:
            return book
    for book in books:
        if title_lower in book.title.lower():
            return book
    return None
