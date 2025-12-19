# BestBookOn

A book recommendation platform that helps users find the best books on any topic, curated from university syllabi and academic programs.

## Live Demo

- **Frontend**: http://localhost:1000
- **API**: http://localhost:8000

## Book Database Sources

### Current Data Source

The current database of **105 books** across **22 academic fields** was curated based on:

1. **Open Syllabus Project Rankings** - Referenced their public rankings of most-assigned texts by field
   - Website: https://opensyllabus.org/
   - Note: Full API access requires subscription; we referenced their public Explorer data

2. **MIT OpenCourseWare** - Referenced course reading lists from publicly available syllabi
   - Website: https://ocw.mit.edu/
   - Courses referenced include: 6.006 (Algorithms), 6.001 (SICP), 18.901 (Topology), etc.

3. **Known Standard Textbooks** - Classic texts widely recognized as standard in their fields
   - Examples: CLRS for algorithms, Rudin for analysis, Mankiw for economics

4. **Open Library API** - Used for ISBN lookup and metadata enrichment
   - Website: https://openlibrary.org/
   - API Docs: https://openlibrary.org/dev/docs/api/search

### Source Association Per Book

Each book in the database includes:

| Field | Description | Example |
|-------|-------------|---------|
| `universitySource.name` | Institution where book is used | "MIT", "Harvard University" |
| `universitySource.context` | Course or program context | "6.006 Introduction to Algorithms" |
| `syllabusCount` | Number of syllabi referencing this book | Currently set to 1 (placeholder) |

### Transparency Note

**Important**: The current university associations are based on:
- My knowledge of where these books are commonly assigned
- Public information from university course catalogs
- Open Syllabus Project's published rankings

They are **not** directly scraped from a live syllabus database. The `syllabusCount` field is currently a placeholder.

### Future Data Sources (Planned)

To build a more comprehensive and verifiable database:

1. **Open Syllabus Project API** (requires subscription)
   - 27M+ syllabi
   - Actual assignment counts
   - Co-assignment data

2. **University Course Catalog Scraping**
   - MIT OCW reading lists
   - Stanford course pages
   - Yale Open Courses

3. **Google Books API** - For additional metadata

4. **WorldCat** - Library holdings data

## Academic Fields Covered

### STEM
- Computer Science (7 books)
- Software Engineering (4 books)
- Machine Learning (5 books)
- Mathematics (6 books)
- Statistics (4 books)
- Physics (5 books)
- Chemistry (3 books)
- Biology (5 books)

### Liberal Arts & Humanities
- Literature (9 books)
- Philosophy (8 books)
- History (6 books)
- Political Science (5 books)
- Sociology (4 books)
- Anthropology (3 books)
- Psychology (5 books)
- Economics (5 books)
- Art History (3 books)
- Music (3 books)

### Professional
- Business (5 books)
- Law (3 books)
- Writing (4 books)
- Design (3 books)

## Project Structure

```
BestBookOn/
├── index.html                 # Frontend homepage
├── css/
│   └── styles.css             # Responsive styles
├── js/
│   ├── app.js                 # Frontend logic (connects to API)
│   └── books-data.js          # Local fallback data
├── backend/
│   ├── main.py                # FastAPI server
│   ├── models.py              # SQLAlchemy database models
│   ├── seed_data.py           # Original seed script
│   ├── scrape_books.py        # Expanded book scraper
│   ├── bestbookon.db          # SQLite database
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # API keys (not committed)
└── README.md
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/api/search?topic=X&audience=Y` | GET | Search books by topic and audience |
| `/api/books/{id}` | GET | Get single book by ID |
| `/api/topics` | GET | List all topics |
| `/api/topics/{slug}/books` | GET | Get books by topic |
| `/api/stats` | GET | Database statistics |

## Running Locally

### Prerequisites
- Python 3.10+
- Node.js (optional, for development)

### Setup

```bash
# Clone and enter directory
cd BestBookOn

# Set up backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Seed the database
python scrape_books.py

# Start backend (port 8000)
uvicorn main:app --host 0.0.0.0 --port 8000

# In another terminal, start frontend (port 1000)
cd ..
python3 -m http.server 1000
```

### With Claude API (Optional)

To get enriched book descriptions:

1. Get an API key from https://console.anthropic.com/
2. Create `backend/.env`:
   ```
   ANTHROPIC_API_KEY=sk-ant-your-key-here
   ```
3. Run `python seed_data.py` instead of `scrape_books.py`

## Contributing

To add more books to the database:

1. Edit `backend/scrape_books.py`
2. Add entries to the `UNIVERSITY_BOOKS` dictionary
3. Include:
   - `title`, `author`
   - `university` - Source institution
   - `course` - Course name/context
   - `topics` - List of topic keywords
   - `audiences` - List of audience descriptors
4. Run `python scrape_books.py` to rebuild the database

## License

MIT License

## Acknowledgments

- [Open Syllabus Project](https://opensyllabus.org/) - For syllabus research and rankings
- [MIT OpenCourseWare](https://ocw.mit.edu/) - For open course materials
- [Open Library](https://openlibrary.org/) - For book metadata API
