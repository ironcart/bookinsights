import anthropic
from config import settings
from sheets import Book

MODEL = "claude-sonnet-4-6"

_client = None


def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _client


def _book_context(book: Book) -> str:
    parts = [f'"{book.title}" by {book.author}']
    if book.format:
        parts.append(f"Format: {book.format}")
    if book.genre:
        parts.append(f"Genre: {book.genre}")
    if book.rating:
        parts.append(f"Reader's rating: {book.rating}")
    if book.status:
        parts.append(f"Status: {book.status}")
    if book.comments:
        parts.append(f"Reader's notes: {book.comments}")
    return " | ".join(parts)


def get_concepts(book: Book) -> dict:
    prompt = f"""The reader has read {_book_context(book)}.

Provide a structured summary of this book's key concepts and ideas that would help the reader remember and apply what they learned. Include:

1. **Core Premise** - The central argument or idea of the book (2-3 sentences)
2. **Key Concepts** - 5-7 main ideas or frameworks from the book, each with a brief explanation
3. **Memorable Quotes or Principles** - 2-3 notable quotes or core principles
4. **Practical Takeaways** - 3-5 actionable things a reader can apply in daily life

Be specific to this book. Do not give generic advice."""

    response = get_client().messages.create(
        model=MODEL,
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    return {"book": book.model_dump(), "concepts": response.content[0].text}


def get_advice(books: list[Book], question: str) -> dict:
    book_list = "\n".join(f"- {_book_context(b)}" for b in books)

    prompt = f"""The reader has read the following books:
{book_list}

They are asking for life advice or guidance on the following:
"{question}"

Drawing specifically from the wisdom, frameworks, and ideas in these books, provide thoughtful, personalized advice.
- Reference specific concepts or ideas from the books by name
- Show how different books complement or reinforce each other if relevant
- Be practical and specific, not generic
- Write in a warm, direct tone"""

    response = get_client().messages.create(
        model=MODEL,
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    return {
        "books": [b.title for b in books],
        "question": question,
        "advice": response.content[0].text,
    }


def get_action_plan(books: list[Book], goal: str, timeframe: str | None = None) -> dict:
    book_list = "\n".join(f"- {_book_context(b)}" for b in books)
    timeframe_line = f"Timeframe: {timeframe}" if timeframe else ""

    prompt = f"""The reader has read the following books:
{book_list}

They want to achieve the following goal:
Goal: "{goal}"
{timeframe_line}

Create a concrete, structured action plan to achieve this goal, drawing directly from the methodologies, frameworks, and advice in these books. Structure it as:

1. **Goal Breakdown** - Split the goal into 2-3 sub-goals
2. **Action Steps** - A numbered list of specific, concrete actions (reference which book each step draws from)
3. **Weekly Rhythm** - A suggested weekly routine or habits based on the books
4. **Milestones** - 3 checkpoints to measure progress
5. **Pitfalls to Avoid** - 2-3 common mistakes these books warn against

Be specific and practical. Every recommendation should tie back to the books."""

    response = get_client().messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    return {
        "goal": goal,
        "timeframe": timeframe,
        "books": [b.title for b in books],
        "action_plan": response.content[0].text,
    }


def get_recommendations(all_books: list[Book], topic: str) -> dict:
    book_list = "\n".join(f"- {_book_context(b)}" for b in all_books)

    prompt = f"""The reader has read the following books:
{book_list}

They want to know which of these books are most relevant to the topic: "{topic}"

From the list above, identify the most relevant books for this topic. For each relevant book:
- Explain specifically why it's relevant to "{topic}"
- Name 1-2 key concepts from that book that directly apply
- Give a relevance score from 1-10

Only include books that are genuinely relevant. Sort by relevance. If none are relevant, say so honestly."""

    response = get_client().messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )
    return {"topic": topic, "recommendations": response.content[0].text}
