from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from auth import verify_api_key
from sheets import get_all_books, find_book
import claude_client

router = APIRouter(tags=["advice & planning"])


class AdviceRequest(BaseModel):
    question: str
    books: list[str] | None = None


class ActionPlanRequest(BaseModel):
    goal: str
    books: list[str] | None = None
    timeframe: str | None = None


def _resolve_books(titles: list[str] | None):
    if titles:
        resolved = []
        missing = []
        for t in titles:
            book = find_book(t)
            if book:
                resolved.append(book)
            else:
                missing.append(t)
        if missing:
            raise HTTPException(
                status_code=404,
                detail=f"Books not found in your reading list: {missing}",
            )
        return resolved
    return get_all_books()


@router.post("/advice", dependencies=[Depends(verify_api_key)])
def get_advice(body: AdviceRequest):
    books = _resolve_books(body.books)
    if not books:
        raise HTTPException(status_code=404, detail="No books found in your reading list")
    return claude_client.get_advice(books, body.question)


@router.post("/action-plan", dependencies=[Depends(verify_api_key)])
def get_action_plan(body: ActionPlanRequest):
    books = _resolve_books(body.books)
    if not books:
        raise HTTPException(status_code=404, detail="No books found in your reading list")
    return claude_client.get_action_plan(books, body.goal, body.timeframe)


@router.get("/recommend", dependencies=[Depends(verify_api_key)])
def recommend(topic: str):
    books = get_all_books()
    if not books:
        raise HTTPException(status_code=404, detail="No books found in your reading list")
    return claude_client.get_recommendations(books, topic)
