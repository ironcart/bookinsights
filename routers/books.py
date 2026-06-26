from fastapi import APIRouter, Depends, HTTPException, Query
from auth import verify_api_key
from sheets import get_all_books, find_book
import claude_client

router = APIRouter(prefix="/books", tags=["books"])


@router.get("", dependencies=[Depends(verify_api_key)])
def list_books(
    format: str | None = Query(None, description="Filter by format, e.g. Book, Audiobook, Article"),
    genre: str | None = Query(None, description="Filter by genre"),
    status: str | None = Query(None, description="Filter by status"),
):
    books = get_all_books()
    if format:
        books = [b for b in books if b.format and format.lower() in b.format.lower()]
    if genre:
        books = [b for b in books if b.genre and genre.lower() in b.genre.lower()]
    if status:
        books = [b for b in books if b.status and status.lower() in b.status.lower()]
    return {"count": len(books), "books": books}


@router.get("/{title}/concepts", dependencies=[Depends(verify_api_key)])
def book_concepts(title: str):
    book = find_book(title)
    if not book:
        raise HTTPException(status_code=404, detail=f"Book '{title}' not found in your reading list")
    return claude_client.get_concepts(book)
