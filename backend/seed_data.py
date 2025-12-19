"""
BestBookOn - Seed Data Script

Populates the database with book recommendations using Claude API for enrichment.
Based on commonly cited textbooks from university syllabi.

Usage:
    python seed_data.py

Requires ANTHROPIC_API_KEY environment variable to be set.
"""

import os
import json
import asyncio
from typing import Optional

from anthropic import Anthropic
from dotenv import load_dotenv

from models import get_engine, get_session, init_db, Book, Topic, Audience

load_dotenv()

# Core book data - sourced from Open Syllabus rankings and known university syllabi
# This is the seed data that will be enriched by Claude
SEED_BOOKS = [
    # Computer Science
    {
        "title": "Introduction to Algorithms",
        "author": "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
        "isbn": "9780262046305",
        "university": "MIT",
        "field": "computer science",
        "course_context": "Core textbook for MIT 6.006 Introduction to Algorithms",
    },
    {
        "title": "Structure and Interpretation of Computer Programs",
        "author": "Harold Abelson, Gerald Jay Sussman",
        "isbn": "9780262510875",
        "university": "MIT",
        "field": "computer science",
        "course_context": "Classic MIT introductory CS textbook",
    },
    {
        "title": "Computer Systems: A Programmer's Perspective",
        "author": "Randal E. Bryant, David R. O'Hallaron",
        "isbn": "9780134092669",
        "university": "Carnegie Mellon University",
        "field": "computer science",
        "course_context": "Core systems programming course at CMU",
    },
    {
        "title": "Design Patterns: Elements of Reusable Object-Oriented Software",
        "author": "Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides",
        "isbn": "9780201633610",
        "university": "Multiple Universities",
        "field": "software engineering",
        "course_context": "Standard software engineering reference worldwide",
    },
    {
        "title": "Clean Code: A Handbook of Agile Software Craftsmanship",
        "author": "Robert C. Martin",
        "isbn": "9780132350884",
        "university": "Multiple Universities",
        "field": "software engineering",
        "course_context": "Professional development and software engineering courses",
    },
    # Machine Learning & AI
    {
        "title": "Pattern Recognition and Machine Learning",
        "author": "Christopher M. Bishop",
        "isbn": "9780387310732",
        "university": "Stanford University",
        "field": "machine learning",
        "course_context": "Graduate-level ML theory course",
    },
    {
        "title": "Deep Learning",
        "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
        "isbn": "9780262035613",
        "university": "MIT",
        "field": "machine learning",
        "course_context": "Standard deep learning textbook at research universities",
    },
    {
        "title": "Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow",
        "author": "Aurélien Géron",
        "isbn": "9781492032649",
        "university": "Multiple Universities",
        "field": "machine learning",
        "course_context": "Practical ML courses and bootcamps",
    },
    {
        "title": "Artificial Intelligence: A Modern Approach",
        "author": "Stuart Russell, Peter Norvig",
        "isbn": "9780134610993",
        "university": "UC Berkeley",
        "field": "artificial intelligence",
        "course_context": "Standard AI textbook used at most universities",
    },
    # Mathematics
    {
        "title": "Calculus",
        "author": "Michael Spivak",
        "isbn": "9780914098911",
        "university": "University of Chicago",
        "field": "mathematics",
        "course_context": "Honors calculus for math majors",
    },
    {
        "title": "Linear Algebra Done Right",
        "author": "Sheldon Axler",
        "isbn": "9783319110790",
        "university": "San Francisco State University",
        "field": "mathematics",
        "course_context": "Second course in linear algebra",
    },
    {
        "title": "Principles of Mathematical Analysis",
        "author": "Walter Rudin",
        "isbn": "9780070542358",
        "university": "Multiple Universities",
        "field": "mathematics",
        "course_context": "Standard undergraduate real analysis text",
    },
    {
        "title": "Abstract Algebra",
        "author": "David S. Dummit, Richard M. Foote",
        "isbn": "9780471433347",
        "university": "Multiple Universities",
        "field": "mathematics",
        "course_context": "Graduate algebra courses",
    },
    # Statistics & Data Science
    {
        "title": "An Introduction to Statistical Learning",
        "author": "Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani",
        "isbn": "9781461471370",
        "university": "Stanford University",
        "field": "statistics",
        "course_context": "Introductory statistical learning course",
    },
    {
        "title": "The Elements of Statistical Learning",
        "author": "Trevor Hastie, Robert Tibshirani, Jerome Friedman",
        "isbn": "9780387848570",
        "university": "Stanford University",
        "field": "statistics",
        "course_context": "Advanced statistical learning",
    },
    {
        "title": "Statistical Inference",
        "author": "George Casella, Roger L. Berger",
        "isbn": "9780534243128",
        "university": "Multiple Universities",
        "field": "statistics",
        "course_context": "Graduate mathematical statistics",
    },
    # Economics
    {
        "title": "Principles of Economics",
        "author": "N. Gregory Mankiw",
        "isbn": "9780357038314",
        "university": "Harvard University",
        "field": "economics",
        "course_context": "Introductory economics course",
    },
    {
        "title": "Microeconomic Theory",
        "author": "Andreu Mas-Colell, Michael D. Whinston, Jerry R. Green",
        "isbn": "9780195073409",
        "university": "Harvard University",
        "field": "economics",
        "course_context": "PhD-level microeconomics",
    },
    {
        "title": "Macroeconomics",
        "author": "Olivier Blanchard",
        "isbn": "9780134897899",
        "university": "MIT",
        "field": "economics",
        "course_context": "Intermediate macroeconomics",
    },
    # Physics
    {
        "title": "The Feynman Lectures on Physics",
        "author": "Richard P. Feynman, Robert B. Leighton, Matthew Sands",
        "isbn": "9780465024933",
        "university": "Caltech",
        "field": "physics",
        "course_context": "Undergraduate physics sequence",
    },
    {
        "title": "Classical Mechanics",
        "author": "Herbert Goldstein, Charles P. Poole, John L. Safko",
        "isbn": "9780201657029",
        "university": "Princeton University",
        "field": "physics",
        "course_context": "Graduate classical mechanics",
    },
    {
        "title": "Introduction to Electrodynamics",
        "author": "David J. Griffiths",
        "isbn": "9781108420419",
        "university": "Multiple Universities",
        "field": "physics",
        "course_context": "Undergraduate electromagnetism",
    },
    {
        "title": "Quantum Mechanics",
        "author": "David J. Griffiths",
        "isbn": "9781107189638",
        "university": "Multiple Universities",
        "field": "physics",
        "course_context": "Undergraduate quantum mechanics",
    },
    # Chemistry
    {
        "title": "Organic Chemistry",
        "author": "Jonathan Clayden, Nick Greeves, Stuart Warren",
        "isbn": "9780199270293",
        "university": "Oxford University",
        "field": "chemistry",
        "course_context": "Undergraduate organic chemistry",
    },
    {
        "title": "Physical Chemistry",
        "author": "Peter Atkins, Julio de Paula",
        "isbn": "9780198769866",
        "university": "Oxford University",
        "field": "chemistry",
        "course_context": "Undergraduate physical chemistry",
    },
    # Biology
    {
        "title": "Molecular Biology of the Cell",
        "author": "Bruce Alberts, Alexander Johnson, Julian Lewis, David Morgan, Martin Raff, Keith Roberts, Peter Walter",
        "isbn": "9780393884821",
        "university": "UCSF",
        "field": "biology",
        "course_context": "Cell and molecular biology",
    },
    {
        "title": "Campbell Biology",
        "author": "Lisa A. Urry, Michael L. Cain, Steven A. Wasserman, Peter V. Minorsky, Rebecca Orr",
        "isbn": "9780135188743",
        "university": "Multiple Universities",
        "field": "biology",
        "course_context": "Introductory biology",
    },
    {
        "title": "Lehninger Principles of Biochemistry",
        "author": "David L. Nelson, Michael M. Cox",
        "isbn": "9781319228002",
        "university": "Multiple Universities",
        "field": "biochemistry",
        "course_context": "Undergraduate biochemistry",
    },
    # Psychology
    {
        "title": "Thinking, Fast and Slow",
        "author": "Daniel Kahneman",
        "isbn": "9780374533557",
        "university": "Princeton University",
        "field": "psychology",
        "course_context": "Behavioral economics and cognitive psychology",
    },
    {
        "title": "Psychology",
        "author": "David G. Myers, C. Nathan DeWall",
        "isbn": "9781319132101",
        "university": "Multiple Universities",
        "field": "psychology",
        "course_context": "Introduction to psychology",
    },
    # Philosophy
    {
        "title": "The Problems of Philosophy",
        "author": "Bertrand Russell",
        "isbn": "9781603864268",
        "university": "Cambridge University",
        "field": "philosophy",
        "course_context": "Introduction to philosophy",
    },
    {
        "title": "Justice: What's the Right Thing to Do?",
        "author": "Michael J. Sandel",
        "isbn": "9780374532505",
        "university": "Harvard University",
        "field": "philosophy",
        "course_context": "Political philosophy and ethics",
    },
    # Business & Finance
    {
        "title": "The Intelligent Investor",
        "author": "Benjamin Graham",
        "isbn": "9780060555665",
        "university": "Columbia Business School",
        "field": "finance",
        "course_context": "Value investing fundamentals",
    },
    {
        "title": "Principles of Corporate Finance",
        "author": "Richard A. Brealey, Stewart C. Myers, Franklin Allen",
        "isbn": "9781260013900",
        "university": "Multiple Universities",
        "field": "finance",
        "course_context": "MBA corporate finance",
    },
    # History
    {
        "title": "Guns, Germs, and Steel",
        "author": "Jared Diamond",
        "isbn": "9780393354324",
        "university": "UCLA",
        "field": "history",
        "course_context": "World history and anthropology",
    },
    {
        "title": "A People's History of the United States",
        "author": "Howard Zinn",
        "isbn": "9780062397348",
        "university": "Multiple Universities",
        "field": "history",
        "course_context": "American history courses",
    },
    # Writing & Communication
    {
        "title": "The Elements of Style",
        "author": "William Strunk Jr., E.B. White",
        "isbn": "9780205309023",
        "university": "Cornell University",
        "field": "writing",
        "course_context": "Writing and composition courses",
    },
    {
        "title": "On Writing Well",
        "author": "William Zinsser",
        "isbn": "9780060891541",
        "university": "Multiple Universities",
        "field": "writing",
        "course_context": "Nonfiction writing courses",
    },
    # Design
    {
        "title": "The Design of Everyday Things",
        "author": "Don Norman",
        "isbn": "9780465050659",
        "university": "UC San Diego",
        "field": "design",
        "course_context": "Human-computer interaction and UX design",
    },
    {
        "title": "Don't Make Me Think",
        "author": "Steve Krug",
        "isbn": "9780321965516",
        "university": "Multiple Universities",
        "field": "design",
        "course_context": "Web usability and UX courses",
    },
]


def create_enrichment_prompt(book: dict) -> str:
    """Create a prompt for Claude to enrich book data."""
    return f"""You are helping build a book recommendation database for BestBookOn, a site that recommends
textbooks based on university syllabi. Generate enriched data for this book.

Book: "{book['title']}" by {book['author']}
Field: {book['field']}
University: {book['university']}
Course Context: {book['course_context']}

Provide a JSON response with these fields:
1. "description": A 2-3 sentence description of what the book covers and its approach (factual, not promotional)
2. "rationale": 2-3 sentences explaining why this book is recommended - what makes it valuable and who benefits most from it
3. "topics": An array of 5-8 lowercase topic keywords/phrases this book is relevant for (e.g., ["algorithms", "data structures", "computer science"])
4. "audiences": An array of 3-5 audience descriptors this book is good for (e.g., ["undergraduate", "has programming experience", "wants theoretical foundation"])
5. "university_context": An expanded 1-2 sentence description of how this book is used in academic settings

Respond with ONLY valid JSON, no other text."""


def get_or_create_topic(session, name: str) -> Topic:
    """Get existing topic or create new one."""
    slug = name.lower().replace(" ", "-").replace("_", "-")
    topic = session.query(Topic).filter_by(slug=slug).first()
    if not topic:
        topic = Topic(name=name, slug=slug)
        session.add(topic)
    return topic


def get_or_create_audience(session, name: str) -> Audience:
    """Get existing audience or create new one."""
    slug = name.lower().replace(" ", "-").replace("_", "-")
    audience = session.query(Audience).filter_by(slug=slug).first()
    if not audience:
        audience = Audience(name=name, slug=slug)
        session.add(audience)
    return audience


def generate_amazon_url(isbn: str, title: str) -> str:
    """Generate Amazon affiliate URL for a book."""
    # Using ISBN for direct product link when available
    affiliate_tag = "bestbookon-20"  # Replace with your actual affiliate tag
    if isbn:
        return f"https://www.amazon.com/dp/{isbn.replace('-', '')}?tag={affiliate_tag}"
    # Fallback to search
    search_term = title.replace(" ", "+")
    return f"https://www.amazon.com/s?k={search_term}&tag={affiliate_tag}"


def enrich_book_with_claude(client: Anthropic, book: dict) -> Optional[dict]:
    """Use Claude API to generate enriched book data."""
    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": create_enrichment_prompt(book)}],
        )

        response_text = message.content[0].text.strip()

        # Handle potential markdown code blocks
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        response_text = response_text.strip()

        return json.loads(response_text)
    except json.JSONDecodeError as e:
        print(f"JSON parse error for {book['title']}: {e}")
        return None
    except Exception as e:
        print(f"Error enriching {book['title']}: {e}")
        return None


def seed_database(use_claude: bool = True):
    """Seed the database with book data."""
    engine = get_engine("sqlite:///bestbookon.db")
    init_db(engine)
    session = get_session(engine)

    client = None
    if use_claude:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            client = Anthropic(api_key=api_key)
        else:
            print("Warning: ANTHROPIC_API_KEY not set. Using fallback descriptions.")
            use_claude = False

    added_count = 0
    skipped_count = 0

    for book_data in SEED_BOOKS:
        # Check if book already exists
        existing = session.query(Book).filter_by(isbn=book_data.get("isbn")).first()
        if existing:
            print(f"Skipping existing book: {book_data['title']}")
            skipped_count += 1
            continue

        print(f"Processing: {book_data['title']}...")

        # Get enriched data from Claude or use fallbacks
        enriched = None
        if use_claude and client:
            enriched = enrich_book_with_claude(client, book_data)

        if enriched:
            description = enriched.get("description", "")
            rationale = enriched.get("rationale", "")
            topics = enriched.get("topics", [book_data["field"]])
            audiences = enriched.get("audiences", ["undergraduate"])
            university_context = enriched.get(
                "university_context", book_data["course_context"]
            )
        else:
            # Fallback data
            description = f"A comprehensive text on {book_data['field']} covering essential concepts and methods."
            rationale = f"Widely used in university courses at {book_data['university']} and other institutions."
            topics = [book_data["field"]]
            audiences = ["undergraduate", "graduate"]
            university_context = book_data["course_context"]

        # Create book record
        book = Book(
            title=book_data["title"],
            author=book_data["author"],
            isbn=book_data.get("isbn"),
            description=description,
            rationale=rationale,
            amazon_url=generate_amazon_url(
                book_data.get("isbn", ""), book_data["title"]
            ),
            university_name=book_data["university"],
            university_context=university_context,
            syllabus_count=1,
        )

        # Add topics
        for topic_name in topics:
            topic = get_or_create_topic(session, topic_name)
            book.topics.append(topic)

        # Add audiences
        for audience_name in audiences:
            audience = get_or_create_audience(session, audience_name)
            book.audiences.append(audience)

        session.add(book)
        added_count += 1

        # Commit periodically to avoid losing progress
        if added_count % 5 == 0:
            session.commit()
            print(f"  Committed {added_count} books...")

    session.commit()
    session.close()

    print(f"\nSeeding complete!")
    print(f"  Added: {added_count} books")
    print(f"  Skipped: {skipped_count} books")


if __name__ == "__main__":
    seed_database(use_claude=True)
