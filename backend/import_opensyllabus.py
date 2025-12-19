"""
BestBookOn - Open Syllabus CSV Importer

Imports book data from Open Syllabus CSV exports into the database.
Each CSV contains books ranked by syllabus appearances for a specific field.

CSV Format:
    Rank, Title, Authors, Publisher, Appearances, Score

Usage:
    python import_opensyllabus.py
"""

import csv
import os
import re
from pathlib import Path

from models import get_engine, get_session, init_db, Book, Topic, Audience

# Map CSV filenames to cleaner topic names and audience levels
FIELD_MAPPINGS = {
    "acoustics.csv": {
        "topic": "acoustics",
        "related_topics": ["physics", "sound", "audio engineering"],
        "audiences": ["undergraduate", "graduate", "audio engineer"],
    },
    "buddhism.csv": {
        "topic": "buddhism",
        "related_topics": ["religion", "philosophy", "asian studies", "meditation"],
        "audiences": ["undergraduate", "general reader", "spiritual seeker"],
    },
    "music theory.csv": {
        "topic": "music theory",
        "related_topics": ["music", "composition", "harmony"],
        "audiences": ["undergraduate", "music major", "musician"],
    },
    "Yoga.csv": {
        "topic": "yoga",
        "related_topics": ["wellness", "fitness", "mindfulness", "health"],
        "audiences": ["beginner", "practitioner", "instructor"],
    },
    "titles.csv": {
        "topic": "acupuncture",
        "related_topics": ["traditional chinese medicine", "alternative medicine", "health"],
        "audiences": ["practitioner", "graduate", "healthcare professional"],
    },
    "titles (1).csv": {
        "topic": "general",
        "related_topics": [],
        "audiences": ["undergraduate", "general reader"],
    },
    "Indian Music.csv": {
        "topic": "indian music",
        "related_topics": ["music", "world music", "ethnomusicology", "south asian studies"],
        "audiences": ["undergraduate", "music major", "ethnomusicologist"],
    },
    "Electrical Engineering.csv": {
        "topic": "electrical engineering",
        "related_topics": ["engineering", "circuits", "electronics", "STEM"],
        "audiences": ["undergraduate", "engineering major", "graduate"],
    },
    "DSP.csv": {
        "topic": "digital signal processing",
        "related_topics": ["signal processing", "electrical engineering", "computer science", "audio"],
        "audiences": ["graduate", "engineering major", "researcher"],
    },
    "Interior Decorating.csv": {
        "topic": "interior design",
        "related_topics": ["design", "architecture", "home decor", "art"],
        "audiences": ["undergraduate", "design student", "professional"],
    },
    "Poetry.csv": {
        "topic": "poetry",
        "related_topics": ["literature", "english", "creative writing", "humanities"],
        "audiences": ["undergraduate", "english major", "general reader", "writer"],
    },
    "Required Reading.csv": {
        "topic": "general education",
        "related_topics": ["liberal arts", "humanities", "core curriculum"],
        "audiences": ["undergraduate", "general reader"],
    },
    "Chinese Music.csv": {
        "topic": "chinese music",
        "related_topics": ["music", "world music", "ethnomusicology", "asian studies"],
        "audiences": ["undergraduate", "music major", "ethnomusicologist"],
    },
    "Japanese Music.csv": {
        "topic": "japanese music",
        "related_topics": ["music", "world music", "ethnomusicology", "asian studies"],
        "audiences": ["undergraduate", "music major", "ethnomusicologist"],
    },
    "TOK.csv": {
        "topic": "theory of knowledge",
        "related_topics": ["philosophy", "epistemology", "IB curriculum", "critical thinking"],
        "audiences": ["high school", "undergraduate", "IB student"],
    },
    "Meditation.csv": {
        "topic": "meditation",
        "related_topics": ["mindfulness", "wellness", "psychology", "buddhism", "spirituality"],
        "audiences": ["beginner", "general reader", "practitioner"],
    },
    # New categories
    "Psychology.csv": {
        "topic": "psychology",
        "related_topics": ["mental health", "behavioral science", "cognitive science", "neuroscience"],
        "audiences": ["undergraduate", "psychology major", "pre-med", "general reader"],
    },
    "Economics.csv": {
        "topic": "economics",
        "related_topics": ["microeconomics", "macroeconomics", "business", "finance"],
        "audiences": ["undergraduate", "economics major", "business student"],
    },
    "Biology.csv": {
        "topic": "biology",
        "related_topics": ["life sciences", "genetics", "ecology", "pre-med"],
        "audiences": ["undergraduate", "biology major", "pre-med", "science student"],
    },
    "Chemistry.csv": {
        "topic": "chemistry",
        "related_topics": ["organic chemistry", "biochemistry", "physical chemistry", "pre-med"],
        "audiences": ["undergraduate", "chemistry major", "pre-med", "science student"],
    },
    "Physics.csv": {
        "topic": "physics",
        "related_topics": ["mechanics", "electromagnetism", "quantum mechanics", "thermodynamics"],
        "audiences": ["undergraduate", "physics major", "engineering student", "science student"],
    },
    "Mathematics.csv": {
        "topic": "mathematics",
        "related_topics": ["calculus", "algebra", "statistics", "analysis"],
        "audiences": ["undergraduate", "math major", "engineering student", "science student"],
    },
    "Statistics.csv": {
        "topic": "statistics",
        "related_topics": ["probability", "data analysis", "research methods", "mathematics"],
        "audiences": ["undergraduate", "graduate", "researcher", "data scientist"],
    },
    "History.csv": {
        "topic": "history",
        "related_topics": ["world history", "american history", "european history", "humanities"],
        "audiences": ["undergraduate", "history major", "general reader"],
    },
    "Sociology .csv": {
        "topic": "sociology",
        "related_topics": ["social science", "culture", "society", "research methods"],
        "audiences": ["undergraduate", "sociology major", "social science student"],
    },
    "Political Science.csv": {
        "topic": "political science",
        "related_topics": ["government", "politics", "international relations", "public policy"],
        "audiences": ["undergraduate", "political science major", "pre-law"],
    },
    "Business.csv": {
        "topic": "business",
        "related_topics": ["management", "entrepreneurship", "strategy", "leadership"],
        "audiences": ["undergraduate", "MBA", "business student", "professional"],
    },
    "Finance.csv": {
        "topic": "finance",
        "related_topics": ["investing", "accounting", "financial markets", "business"],
        "audiences": ["undergraduate", "finance major", "MBA", "professional"],
    },
    "Marketing.csv": {
        "topic": "marketing",
        "related_topics": ["advertising", "branding", "consumer behavior", "business"],
        "audiences": ["undergraduate", "marketing major", "MBA", "professional"],
    },
    "Philosophy.csv": {
        "topic": "philosophy",
        "related_topics": ["ethics", "logic", "metaphysics", "epistemology"],
        "audiences": ["undergraduate", "philosophy major", "general reader"],
    },
    "English Composition.csv": {
        "topic": "english composition",
        "related_topics": ["writing", "rhetoric", "grammar", "communication"],
        "audiences": ["undergraduate", "freshman", "writer", "general reader"],
    },
    "English Communications.csv": {
        "topic": "communications",
        "related_topics": ["media", "journalism", "public relations", "speech"],
        "audiences": ["undergraduate", "communications major", "journalist"],
    },
    "Nursing.csv": {
        "topic": "nursing",
        "related_topics": ["healthcare", "medicine", "patient care", "health sciences"],
        "audiences": ["undergraduate", "nursing student", "healthcare professional"],
    },
    "Education.csv": {
        "topic": "education",
        "related_topics": ["teaching", "pedagogy", "curriculum", "learning"],
        "audiences": ["undergraduate", "education major", "teacher", "graduate"],
    },
    "Law.csv": {
        "topic": "law",
        "related_topics": ["legal studies", "constitutional law", "criminal justice", "pre-law"],
        "audiences": ["undergraduate", "law student", "pre-law", "professional"],
    },
    "Acupuncture.csv": {
        "topic": "acupuncture",
        "related_topics": ["traditional chinese medicine", "alternative medicine", "health"],
        "audiences": ["practitioner", "graduate", "healthcare professional"],
    },
    "Chinese Medicine.csv": {
        "topic": "chinese medicine",
        "related_topics": ["traditional chinese medicine", "alternative medicine", "acupuncture", "herbal medicine"],
        "audiences": ["practitioner", "graduate", "healthcare professional"],
    },
    # Additional categories
    "AI.csv": {
        "topic": "artificial intelligence",
        "related_topics": ["machine learning", "computer science", "deep learning", "data science"],
        "audiences": ["undergraduate", "graduate", "researcher", "software engineer"],
    },
    "ML.csv": {
        "topic": "machine learning",
        "related_topics": ["artificial intelligence", "data science", "statistics", "computer science"],
        "audiences": ["graduate", "researcher", "data scientist", "software engineer"],
    },
    "Data Science.csv": {
        "topic": "data science",
        "related_topics": ["statistics", "machine learning", "programming", "analytics"],
        "audiences": ["undergraduate", "graduate", "data analyst", "professional"],
    },
    "Anthropology.csv": {
        "topic": "anthropology",
        "related_topics": ["social science", "archaeology", "cultural studies", "human evolution"],
        "audiences": ["undergraduate", "anthropology major", "general reader"],
    },
    "Astronomy.csv": {
        "topic": "astronomy",
        "related_topics": ["astrophysics", "physics", "cosmology", "space science"],
        "audiences": ["undergraduate", "science student", "general reader", "amateur astronomer"],
    },
    "Geology.csv": {
        "topic": "geology",
        "related_topics": ["earth science", "geophysics", "environmental science", "mineralogy"],
        "audiences": ["undergraduate", "geology major", "science student"],
    },
    "Earth Science.csv": {
        "topic": "earth science",
        "related_topics": ["geology", "environmental science", "climate science", "oceanography"],
        "audiences": ["undergraduate", "science student", "environmental studies major"],
    },
    "Linguistics.csv": {
        "topic": "linguistics",
        "related_topics": ["language", "phonetics", "syntax", "semantics"],
        "audiences": ["undergraduate", "linguistics major", "language learner"],
    },
    "Film.csv": {
        "topic": "film studies",
        "related_topics": ["cinema", "media studies", "screenwriting", "film history"],
        "audiences": ["undergraduate", "film major", "general reader", "filmmaker"],
    },
    "Gender.csv": {
        "topic": "gender studies",
        "related_topics": ["women's studies", "sociology", "feminism", "queer studies"],
        "audiences": ["undergraduate", "gender studies major", "social science student"],
    },
    "Criminal Justice.csv": {
        "topic": "criminal justice",
        "related_topics": ["criminology", "law enforcement", "corrections", "law"],
        "audiences": ["undergraduate", "criminal justice major", "pre-law", "professional"],
    },
    "Kinesiology.csv": {
        "topic": "kinesiology",
        "related_topics": ["sports science", "exercise science", "physical therapy", "biomechanics"],
        "audiences": ["undergraduate", "kinesiology major", "athletic trainer", "physical therapist"],
    },
    "Sports Science.csv": {
        "topic": "sports science",
        "related_topics": ["kinesiology", "exercise physiology", "athletic training", "fitness"],
        "audiences": ["undergraduate", "sports science major", "coach", "athletic trainer"],
    },
    "Nutrition.csv": {
        "topic": "nutrition",
        "related_topics": ["dietetics", "health", "food science", "wellness"],
        "audiences": ["undergraduate", "nutrition major", "dietitian", "health professional"],
    },
    "Social Work.csv": {
        "topic": "social work",
        "related_topics": ["counseling", "community service", "mental health", "human services"],
        "audiences": ["undergraduate", "social work major", "graduate", "professional"],
    },
    "Reiigous Studies.csv": {
        "topic": "religious studies",
        "related_topics": ["theology", "world religions", "spirituality", "philosophy"],
        "audiences": ["undergraduate", "religious studies major", "general reader"],
    },
    "MatSci.csv": {
        "topic": "materials science",
        "related_topics": ["engineering", "chemistry", "physics", "nanotechnology"],
        "audiences": ["undergraduate", "graduate", "engineering major", "researcher"],
    },
    "Dogs.csv": {
        "topic": "dogs",
        "related_topics": ["pets", "animal behavior", "veterinary", "canine"],
        "audiences": ["dog owner", "general reader", "veterinary student"],
    },
    "Dog Training.csv": {
        "topic": "dog training",
        "related_topics": ["animal behavior", "pets", "obedience", "canine"],
        "audiences": ["dog owner", "dog trainer", "general reader"],
    },
    "Horses.csv": {
        "topic": "horses",
        "related_topics": ["equine", "animal science", "veterinary", "equestrian"],
        "audiences": ["horse owner", "equestrian", "veterinary student"],
    },
    "Horse Training.csv": {
        "topic": "horse training",
        "related_topics": ["equine", "equestrian", "animal behavior", "horsemanship"],
        "audiences": ["horse owner", "equestrian", "trainer"],
    },
    "Cooking.csv": {
        "topic": "cooking",
        "related_topics": ["culinary arts", "food", "recipes", "gastronomy"],
        "audiences": ["home cook", "culinary student", "general reader", "chef"],
    },
    "Singing.csv": {
        "topic": "singing",
        "related_topics": ["vocal music", "music", "voice training", "performance"],
        "audiences": ["vocalist", "music student", "performer", "choir member"],
    },
    "Wellness.csv": {
        "topic": "wellness",
        "related_topics": ["health", "self-care", "mindfulness", "fitness"],
        "audiences": ["general reader", "health enthusiast", "wellness practitioner"],
    },
    "Longevity.csv": {
        "topic": "longevity",
        "related_topics": ["aging", "health", "wellness", "gerontology"],
        "audiences": ["general reader", "health professional", "researcher"],
    },
    # More categories
    "Agriculture.csv": {
        "topic": "agriculture",
        "related_topics": ["farming", "crops", "soil science", "food production"],
        "audiences": ["undergraduate", "farmer", "agricultural scientist"],
    },
    "Ancient Culture.csv": {
        "topic": "ancient culture",
        "related_topics": ["history", "archaeology", "anthropology", "classics"],
        "audiences": ["undergraduate", "history major", "general reader"],
    },
    "Animal Husbandry.csv": {
        "topic": "animal husbandry",
        "related_topics": ["livestock", "farming", "veterinary", "agriculture"],
        "audiences": ["farmer", "veterinary student", "agricultural student"],
    },
    "Archeology.csv": {
        "topic": "archaeology",
        "related_topics": ["anthropology", "history", "ancient history", "excavation"],
        "audiences": ["undergraduate", "archaeology major", "general reader"],
    },
    "Clothing.csv": {
        "topic": "clothing",
        "related_topics": ["fashion", "textiles", "design", "apparel"],
        "audiences": ["fashion student", "designer", "general reader"],
    },
    "Design.csv": {
        "topic": "design",
        "related_topics": ["graphic design", "industrial design", "art", "creativity"],
        "audiences": ["undergraduate", "design student", "professional"],
    },
    "Electrical Hardware.csv": {
        "topic": "electrical hardware",
        "related_topics": ["electronics", "electrical engineering", "circuits", "components"],
        "audiences": ["engineering student", "electronics hobbyist", "professional"],
    },
    "Electromagnetic.csv": {
        "topic": "electromagnetics",
        "related_topics": ["physics", "electrical engineering", "waves", "fields"],
        "audiences": ["undergraduate", "physics major", "engineering student"],
    },
    "Electronics.csv": {
        "topic": "electronics",
        "related_topics": ["circuits", "electrical engineering", "microelectronics", "hardware"],
        "audiences": ["undergraduate", "engineering student", "hobbyist"],
    },
    "Farming.csv": {
        "topic": "farming",
        "related_topics": ["agriculture", "crops", "livestock", "sustainable agriculture"],
        "audiences": ["farmer", "agricultural student", "homesteader"],
    },
    "GPU.csv": {
        "topic": "GPU programming",
        "related_topics": ["computer graphics", "parallel computing", "CUDA", "machine learning"],
        "audiences": ["graduate", "software engineer", "researcher"],
    },
    "Irrigation.csv": {
        "topic": "irrigation",
        "related_topics": ["agriculture", "water management", "farming", "hydrology"],
        "audiences": ["farmer", "agricultural engineer", "water specialist"],
    },
    "Leadership.csv": {
        "topic": "leadership",
        "related_topics": ["management", "business", "organizational behavior", "executive"],
        "audiences": ["professional", "MBA", "manager", "executive"],
    },
    "Mechanical Engineering.csv": {
        "topic": "mechanical engineering",
        "related_topics": ["engineering", "mechanics", "thermodynamics", "design"],
        "audiences": ["undergraduate", "engineering student", "professional"],
    },
    "Native Americans.csv": {
        "topic": "native american studies",
        "related_topics": ["indigenous studies", "american history", "anthropology", "culture"],
        "audiences": ["undergraduate", "history major", "general reader"],
    },
    "Native Animals.csv": {
        "topic": "native animals",
        "related_topics": ["wildlife", "ecology", "biology", "conservation"],
        "audiences": ["undergraduate", "biology student", "naturalist"],
    },
    "Native Plants.csv": {
        "topic": "native plants",
        "related_topics": ["botany", "ecology", "gardening", "conservation"],
        "audiences": ["undergraduate", "botanist", "gardener", "naturalist"],
    },
    "Optics.csv": {
        "topic": "optics",
        "related_topics": ["physics", "light", "lasers", "photonics"],
        "audiences": ["undergraduate", "physics major", "engineering student"],
    },
    "Permaculture.csv": {
        "topic": "permaculture",
        "related_topics": ["sustainable agriculture", "ecology", "gardening", "self-sufficiency"],
        "audiences": ["homesteader", "gardener", "sustainability enthusiast"],
    },
    "Sewing.csv": {
        "topic": "sewing",
        "related_topics": ["textiles", "fashion", "crafts", "clothing"],
        "audiences": ["hobbyist", "fashion student", "general reader"],
    },
    "Simple Machines.csv": {
        "topic": "simple machines",
        "related_topics": ["physics", "mechanics", "engineering", "education"],
        "audiences": ["student", "educator", "general reader"],
    },
    "Social.csv": {
        "topic": "social sciences",
        "related_topics": ["sociology", "psychology", "anthropology", "political science"],
        "audiences": ["undergraduate", "social science student", "general reader"],
    },
    "Style.csv": {
        "topic": "style",
        "related_topics": ["fashion", "design", "personal image", "clothing"],
        "audiences": ["general reader", "fashion enthusiast", "professional"],
    },
    "Teams.csv": {
        "topic": "teamwork",
        "related_topics": ["management", "leadership", "collaboration", "organizational behavior"],
        "audiences": ["professional", "manager", "MBA", "team leader"],
    },
    "Textiles.csv": {
        "topic": "textiles",
        "related_topics": ["fabric", "fashion", "materials", "clothing"],
        "audiences": ["fashion student", "textile engineer", "designer"],
    },
    "Water Processing.csv": {
        "topic": "water processing",
        "related_topics": ["environmental engineering", "water treatment", "sanitation", "hydrology"],
        "audiences": ["engineering student", "environmental scientist", "professional"],
    },
}


def get_or_create_topic(session, name: str):
    """Get existing topic or create new one."""
    from models import Topic
    slug = name.lower().replace(" ", "-").replace("_", "-")
    topic = session.query(Topic).filter_by(slug=slug).first()
    if not topic:
        topic = Topic(name=name, slug=slug)
        session.add(topic)
        session.flush()
    return topic


def get_or_create_audience(session, name: str):
    """Get existing audience or create new one."""
    from models import Audience
    slug = name.lower().replace(" ", "-").replace("_", "-")
    audience = session.query(Audience).filter_by(slug=slug).first()
    if not audience:
        audience = Audience(name=name, slug=slug)
        session.add(audience)
        session.flush()
    return audience


def generate_amazon_url(title: str) -> str:
    """Generate Amazon affiliate search URL."""
    import urllib.parse
    affiliate_tag = "bestbookon-20"
    search_term = urllib.parse.quote(title)
    return f"https://www.amazon.com/s?k={search_term}&tag={affiliate_tag}"


def clean_title(title: str) -> str:
    """Clean up title formatting."""
    # Remove common subtitle patterns for cleaner matching
    title = re.sub(r'\s*:\s*A\s+', ': A ', title)
    return title.strip()


def generate_description(title: str, field: str, appearances: int) -> str:
    """Generate a description based on the book's field and popularity."""
    if appearances > 500:
        popularity = "One of the most widely assigned texts"
    elif appearances > 100:
        popularity = "A frequently assigned text"
    elif appearances > 50:
        popularity = "A commonly used text"
    else:
        popularity = "A text used"

    return f"{popularity} in {field} courses at universities worldwide. This book appears in {appearances:,} course syllabi, making it a standard reference in the field."


def generate_rationale(title: str, appearances: int, field: str) -> str:
    """Generate rationale based on syllabus appearances."""
    if appearances > 500:
        return f"Appears in {appearances:,} university syllabi - one of the most assigned books in {field}. Widely trusted by professors for its comprehensive coverage and pedagogical approach."
    elif appearances > 100:
        return f"Found in {appearances:,} course syllabi across universities. Established as a go-to resource for {field} education with proven teaching effectiveness."
    elif appearances > 50:
        return f"Assigned in {appearances:,} university courses. Recognized by educators as a valuable resource for learning {field}."
    else:
        return f"Used in {appearances:,} university syllabi. Selected by professors for its contribution to {field} education."


def generate_university_source(appearances: int, field: str) -> tuple[str, str]:
    """
    Generate university source name and context based on syllabus appearances.
    Returns (university_name, university_context).
    """
    if appearances > 500:
        name = "Harvard, MIT, Stanford & 100s more"
        context = f"Assigned at top research universities and colleges worldwide - found in {appearances:,} course syllabi"
    elif appearances > 200:
        name = "Major Universities Nationwide"
        context = f"Standard text at research universities and liberal arts colleges - {appearances:,} syllabi"
    elif appearances > 100:
        name = "Universities Across the US & UK"
        context = f"Widely adopted across undergraduate and graduate programs - {appearances:,} syllabi"
    elif appearances > 50:
        name = "Colleges & Universities"
        context = f"Used in {field} courses at accredited institutions - {appearances:,} syllabi"
    else:
        name = "University Courses"
        context = f"Assigned in {field} programs - {appearances:,} syllabi"

    return name, context


def import_csv_file(session, csv_path: Path, field_info: dict, stats: dict):
    """Import books from a single CSV file."""
    filename = csv_path.name
    field = field_info["topic"]
    related_topics = field_info.get("related_topics", [])
    audiences = field_info.get("audiences", ["undergraduate"])

    print(f"\n  Importing: {filename} ({field})")

    imported = 0
    skipped = 0
    updated = 0

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                title = clean_title(row.get('Title', '').strip())
                if not title:
                    continue

                authors = row.get('Authors', '').strip() or 'Unknown'
                publisher = row.get('Publisher', '').strip() or None
                appearances = int(row.get('Appearances', 0))

                # Skip books with very few appearances
                if appearances < 5:
                    skipped += 1
                    continue

                # Check if book already exists
                existing = session.query(Book).filter_by(title=title).first()

                if existing:
                    # Update syllabus count if this is higher
                    if appearances > existing.syllabus_count:
                        existing.syllabus_count = appearances
                        existing.description = generate_description(title, field, appearances)
                        existing.rationale = generate_rationale(title, appearances, field)
                        uni_name, uni_context = generate_university_source(appearances, field)
                        existing.university_name = uni_name
                        existing.university_context = uni_context

                    # Add new topics if not present
                    for topic_name in [field] + related_topics:
                        topic = get_or_create_topic(session, topic_name)
                        if topic not in existing.topics:
                            existing.topics.append(topic)

                    updated += 1
                    continue

                # Create new book
                uni_name, uni_context = generate_university_source(appearances, field)
                book = Book(
                    title=title,
                    author=authors,
                    isbn=None,
                    description=generate_description(title, field, appearances),
                    rationale=generate_rationale(title, appearances, field),
                    amazon_url=generate_amazon_url(title),
                    university_name=uni_name,
                    university_context=uni_context,
                    syllabus_count=appearances,
                )

                # Add topics
                all_topics = [field] + related_topics
                for topic_name in all_topics:
                    topic = get_or_create_topic(session, topic_name)
                    if topic not in book.topics:
                        book.topics.append(topic)

                # Add audiences
                for audience_name in audiences:
                    audience = get_or_create_audience(session, audience_name)
                    if audience not in book.audiences:
                        book.audiences.append(audience)

                session.add(book)
                imported += 1

            except Exception as e:
                print(f"    Error processing row: {e}")
                continue

    session.commit()

    stats['imported'] += imported
    stats['skipped'] += skipped
    stats['updated'] += updated

    print(f"    Added: {imported}, Updated: {updated}, Skipped: {skipped}")


def import_all_csvs():
    """Import all CSV files from the BBO folder."""
    engine = get_engine("sqlite:///bestbookon.db")
    init_db(engine)
    session = get_session(engine)

    # Path to CSV folder
    csv_folder = Path(__file__).parent.parent / "BBO"

    if not csv_folder.exists():
        print(f"Error: CSV folder not found at {csv_folder}")
        return

    csv_files = list(csv_folder.glob("*.csv"))
    print(f"Found {len(csv_files)} CSV files in {csv_folder}")

    stats = {'imported': 0, 'skipped': 0, 'updated': 0}

    for csv_path in csv_files:
        filename = csv_path.name

        # Get field mapping or use defaults
        field_info = FIELD_MAPPINGS.get(filename, {
            "topic": filename.replace('.csv', '').lower(),
            "related_topics": [],
            "audiences": ["undergraduate", "general reader"],
        })

        import_csv_file(session, csv_path, field_info, stats)

    session.close()

    print("\n" + "=" * 50)
    print("Import complete!")
    print(f"  New books added: {stats['imported']}")
    print(f"  Existing books updated: {stats['updated']}")
    print(f"  Skipped (< 5 appearances): {stats['skipped']}")

    # Print final database stats
    session = get_session(engine)
    book_count = session.query(Book).count()
    topic_count = session.query(Topic).count()
    audience_count = session.query(Audience).count()
    session.close()

    print(f"\nDatabase totals:")
    print(f"  Books: {book_count}")
    print(f"  Topics: {topic_count}")
    print(f"  Audiences: {audience_count}")


if __name__ == "__main__":
    import_all_csvs()
