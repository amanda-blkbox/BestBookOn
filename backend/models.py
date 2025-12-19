"""
BestBookOn - Database Models

SQLAlchemy models for the book recommendation database.
"""

from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    Table,
    ForeignKey,
    create_engine,
)
from sqlalchemy.orm import relationship, declarative_base, sessionmaker

Base = declarative_base()

# Association table for many-to-many relationship between books and topics
book_topics = Table(
    "book_topics",
    Base.metadata,
    Column("book_id", Integer, ForeignKey("books.id"), primary_key=True),
    Column("topic_id", Integer, ForeignKey("topics.id"), primary_key=True),
)

# Association table for books and audience levels
book_audiences = Table(
    "book_audiences",
    Base.metadata,
    Column("book_id", Integer, ForeignKey("books.id"), primary_key=True),
    Column("audience_id", Integer, ForeignKey("audiences.id"), primary_key=True),
)


class Book(Base):
    """Model representing a book recommendation."""

    __tablename__ = "books"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, index=True)
    author = Column(String(500), nullable=False)
    isbn = Column(String(20), unique=True, nullable=True, index=True)
    description = Column(Text, nullable=False)
    rationale = Column(Text, nullable=False)
    amazon_url = Column(String(1000), nullable=True)

    # University source information
    university_name = Column(String(200), nullable=False)
    university_context = Column(Text, nullable=False)

    # Metadata
    syllabus_count = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    topics = relationship("Topic", secondary=book_topics, back_populates="books")
    audiences = relationship(
        "Audience", secondary=book_audiences, back_populates="books"
    )

    def to_dict(self):
        """Convert book to dictionary for API response."""
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "description": self.description,
            "rationale": self.rationale,
            "amazonUrl": self.amazon_url,
            "universitySource": {
                "name": self.university_name,
                "context": self.university_context,
            },
            "topics": [topic.name for topic in self.topics],
            "audienceLevels": [audience.name for audience in self.audiences],
            "syllabusCount": self.syllabus_count,
        }


class Topic(Base):
    """Model representing a topic/subject area."""

    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)

    books = relationship("Book", secondary=book_topics, back_populates="topics")


class Audience(Base):
    """Model representing an audience level/type."""

    __tablename__ = "audiences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)

    books = relationship("Book", secondary=book_audiences, back_populates="audiences")


def get_engine(database_url: str = "sqlite:///bestbookon.db"):
    """Create and return database engine."""
    return create_engine(database_url, echo=False)


def get_session(engine):
    """Create and return a database session."""
    Session = sessionmaker(bind=engine)
    return Session()


def init_db(engine):
    """Initialize database tables."""
    Base.metadata.create_all(engine)
