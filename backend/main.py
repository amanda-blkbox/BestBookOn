"""
BestBookOn - FastAPI Backend

REST API for the book recommendation service.
Provides endpoints for searching and retrieving book recommendations.
"""

import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import or_, func
from sqlalchemy.orm import joinedload

from models import get_engine, get_session, init_db, Book, Topic, Audience

# Path to store requested topics
REQUESTS_CSV = Path(__file__).parent / "requested_topics.csv"

# Initialize FastAPI app
app = FastAPI(
    title="BestBookOn API",
    description="API for university-sourced book recommendations",
    version="1.0.0",
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
DATABASE_URL = "sqlite:///bestbookon.db"
engine = get_engine(DATABASE_URL)
init_db(engine)


class SearchRequest(BaseModel):
    """Request model for book search."""

    topic: str
    audience: Optional[str] = None


class BookResponse(BaseModel):
    """Response model for a book."""

    id: int
    title: str
    author: str
    isbn: Optional[str]
    description: str
    rationale: str
    amazonUrl: Optional[str]
    universitySource: dict
    topics: list[str]
    audienceLevels: list[str]
    syllabusCount: int


class SearchResponse(BaseModel):
    """Response model for search results."""

    query: dict
    count: int
    books: list[BookResponse]


def log_topic_request(topic: str, audience: Optional[str] = None):
    """Log a topic request to CSV for future curation."""
    file_exists = REQUESTS_CSV.exists()

    with open(REQUESTS_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "topic", "audience"])
        writer.writerow([datetime.now().isoformat(), topic, audience or ""])


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "BestBookOn API"}


@app.get("/api/search", response_model=SearchResponse)
def search_books(
    topic: str = Query(..., min_length=1, description="Topic to search for"),
    audience: Optional[str] = Query(
        None, description="Audience description (optional)"
    ),
    limit: int = Query(20, ge=1, le=100, description="Maximum results to return"),
):
    """
    Search for book recommendations based on topic and audience.

    The search matches against:
    - Book titles
    - Topic tags
    - Book descriptions
    - Audience levels (if provided)

    Results are ranked by relevance.
    """
    session = get_session(engine)

    try:
        # Normalize search terms
        topic_terms = topic.lower().strip().split()
        audience_terms = audience.lower().strip().split() if audience else []

        # Build base query with eager loading of relationships
        query = session.query(Book).options(
            joinedload(Book.topics), joinedload(Book.audiences)
        )

        # Score-based ranking using a subquery approach
        # We'll fetch candidates and score them in Python for flexibility

        # First, get candidate books that match any search term
        topic_conditions = []
        for term in topic_terms:
            if len(term) > 2:  # Skip very short terms
                pattern = f"%{term}%"
                topic_conditions.append(Book.title.ilike(pattern))
                topic_conditions.append(Book.description.ilike(pattern))

        # Also check topic tags
        if topic_terms:
            query = query.outerjoin(Book.topics)
            for term in topic_terms:
                if len(term) > 2:
                    topic_conditions.append(Topic.name.ilike(f"%{term}%"))

        if not topic_conditions:
            return SearchResponse(
                query={"topic": topic, "audience": audience}, count=0, books=[]
            )

        # Apply OR filter for all conditions
        query = query.filter(or_(*topic_conditions)).distinct()

        # Get all matching books
        candidates = query.all()

        # Score each book
        scored_books = []
        for book in candidates:
            score = calculate_relevance_score(book, topic_terms, audience_terms)
            if score > 0:
                scored_books.append((book, score))

        # Sort by score descending
        scored_books.sort(key=lambda x: x[1], reverse=True)

        # Limit results
        top_books = [book for book, score in scored_books[:limit]]

        # Convert to response format
        book_responses = [BookResponse(**book.to_dict()) for book in top_books]

        # Log request if no results found
        if len(book_responses) == 0:
            log_topic_request(topic, audience)

        return SearchResponse(
            query={"topic": topic, "audience": audience},
            count=len(book_responses),
            books=book_responses,
        )

    finally:
        session.close()


def calculate_relevance_score(
    book: Book, topic_terms: list[str], audience_terms: list[str]
) -> int:
    """
    Calculate relevance score for a book based on search terms.

    Scoring weights:
    - Title match: 10 points per term
    - Topic tag match: 8 points per term
    - Description match: 3 points per term
    - Audience match: 6 points per term
    """
    score = 0
    title_lower = book.title.lower()
    description_lower = book.description.lower()
    topic_names = [t.name.lower() for t in book.topics]
    audience_names = [a.name.lower() for a in book.audiences]

    for term in topic_terms:
        if len(term) <= 2:
            continue

        # Title match (highest weight)
        if term in title_lower:
            score += 10

        # Topic tag match
        for topic_name in topic_names:
            if term in topic_name or topic_name in term:
                score += 8
                break

        # Description match
        if term in description_lower:
            score += 3

    # Audience matching
    for term in audience_terms:
        if len(term) <= 2:
            continue

        for audience_name in audience_names:
            if term in audience_name or audience_name in term:
                score += 6
                break

    return score


@app.get("/api/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int):
    """Get a specific book by ID."""
    session = get_session(engine)

    try:
        book = (
            session.query(Book)
            .options(joinedload(Book.topics), joinedload(Book.audiences))
            .filter(Book.id == book_id)
            .first()
        )

        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        return BookResponse(**book.to_dict())

    finally:
        session.close()


@app.get("/api/topics")
def list_topics():
    """List all available topics."""
    session = get_session(engine)

    try:
        topics = session.query(Topic).order_by(Topic.name).all()
        return {
            "count": len(topics),
            "topics": [{"id": t.id, "name": t.name, "slug": t.slug} for t in topics],
        }

    finally:
        session.close()


@app.get("/api/topics/{topic_slug}/books", response_model=SearchResponse)
def get_books_by_topic(
    topic_slug: str,
    limit: int = Query(20, ge=1, le=100),
):
    """Get all books for a specific topic."""
    session = get_session(engine)

    try:
        topic = session.query(Topic).filter(Topic.slug == topic_slug).first()

        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")

        books = (
            session.query(Book)
            .options(joinedload(Book.topics), joinedload(Book.audiences))
            .join(Book.topics)
            .filter(Topic.id == topic.id)
            .limit(limit)
            .all()
        )

        book_responses = [BookResponse(**book.to_dict()) for book in books]

        return SearchResponse(
            query={"topic": topic.name, "audience": None},
            count=len(book_responses),
            books=book_responses,
        )

    finally:
        session.close()


@app.get("/api/stats")
def get_stats():
    """Get database statistics."""
    session = get_session(engine)

    try:
        book_count = session.query(func.count(Book.id)).scalar()
        topic_count = session.query(func.count(Topic.id)).scalar()
        audience_count = session.query(func.count(Audience.id)).scalar()

        return {
            "books": book_count,
            "topics": topic_count,
            "audiences": audience_count,
        }

    finally:
        session.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
