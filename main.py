from fastapi import FastAPI
from routers import books, advice

app = FastAPI(
    title="BookInsights API",
    description="Turn your reading list into personalised knowledge, advice, and action plans.",
    version="0.1.0",
)

app.include_router(books.router)
app.include_router(advice.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
