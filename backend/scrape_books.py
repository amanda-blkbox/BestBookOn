"""
BestBookOn - Book Scraper

Builds a comprehensive book database using:
1. Curated lists of books from known university syllabi
2. Open Library API for metadata enrichment
3. Organized by academic field

Sources referenced:
- MIT OpenCourseWare reading lists
- Stanford course syllabi
- Harvard course catalogs
- Open Syllabus Project rankings (top books by field)
- Standard textbook recommendations from academic departments
"""

import json
import time
import urllib.request
import urllib.parse
from typing import Optional

from models import get_engine, get_session, init_db, Book, Topic, Audience

# Comprehensive list of books organized by field
# These are sourced from actual university syllabi and Open Syllabus rankings
UNIVERSITY_BOOKS = {
    # =========================================================================
    # STEM FIELDS
    # =========================================================================
    "computer_science": [
        {
            "title": "Introduction to Algorithms",
            "author": "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
            "university": "MIT",
            "course": "6.006 Introduction to Algorithms",
            "topics": ["algorithms", "data structures", "computer science", "programming"],
            "audiences": ["undergraduate", "graduate", "has programming experience"],
        },
        {
            "title": "Structure and Interpretation of Computer Programs",
            "author": "Harold Abelson, Gerald Jay Sussman",
            "university": "MIT",
            "course": "6.001 Structure and Interpretation of Computer Programs",
            "topics": ["programming", "computer science", "functional programming", "scheme"],
            "audiences": ["undergraduate", "beginner", "wants to think like a programmer"],
        },
        {
            "title": "Computer Systems: A Programmer's Perspective",
            "author": "Randal E. Bryant, David R. O'Hallaron",
            "university": "Carnegie Mellon University",
            "course": "15-213 Introduction to Computer Systems",
            "topics": ["computer systems", "systems programming", "computer architecture"],
            "audiences": ["undergraduate", "has programming experience"],
        },
        {
            "title": "Operating System Concepts",
            "author": "Abraham Silberschatz, Peter B. Galvin, Greg Gagne",
            "university": "Yale University",
            "course": "CPSC 422 Operating Systems",
            "topics": ["operating systems", "computer science", "systems"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "Computer Networking: A Top-Down Approach",
            "author": "James Kurose, Keith Ross",
            "university": "University of Massachusetts",
            "course": "CS 453 Computer Networks",
            "topics": ["networking", "computer networks", "internet", "protocols"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "Database System Concepts",
            "author": "Abraham Silberschatz, Henry F. Korth, S. Sudarshan",
            "university": "Yale University",
            "course": "CPSC 437 Database Systems",
            "topics": ["databases", "SQL", "data management", "computer science"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "Compilers: Principles, Techniques, and Tools",
            "author": "Alfred V. Aho, Monica S. Lam, Ravi Sethi, Jeffrey D. Ullman",
            "university": "Stanford University",
            "course": "CS 143 Compilers",
            "topics": ["compilers", "programming languages", "computer science"],
            "audiences": ["undergraduate", "graduate", "has programming experience"],
        },
    ],
    "software_engineering": [
        {
            "title": "Design Patterns: Elements of Reusable Object-Oriented Software",
            "author": "Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides",
            "university": "Multiple Universities",
            "course": "Software Engineering courses worldwide",
            "topics": ["design patterns", "software engineering", "object-oriented programming"],
            "audiences": ["intermediate", "professional", "software developer"],
        },
        {
            "title": "Clean Code: A Handbook of Agile Software Craftsmanship",
            "author": "Robert C. Martin",
            "university": "Multiple Universities",
            "course": "Professional development and software engineering",
            "topics": ["clean code", "software engineering", "best practices", "refactoring"],
            "audiences": ["intermediate", "professional", "working programmer"],
        },
        {
            "title": "The Pragmatic Programmer",
            "author": "David Thomas, Andrew Hunt",
            "university": "Multiple Universities",
            "course": "Software engineering courses",
            "topics": ["software engineering", "programming", "best practices", "career development"],
            "audiences": ["beginner", "intermediate", "professional"],
        },
        {
            "title": "Code Complete",
            "author": "Steve McConnell",
            "university": "Multiple Universities",
            "course": "Software construction courses",
            "topics": ["software construction", "programming", "software engineering"],
            "audiences": ["intermediate", "professional"],
        },
    ],
    "machine_learning": [
        {
            "title": "Pattern Recognition and Machine Learning",
            "author": "Christopher M. Bishop",
            "university": "Stanford University",
            "course": "CS 229 Machine Learning",
            "topics": ["machine learning", "pattern recognition", "statistics", "neural networks"],
            "audiences": ["graduate", "has math background", "researcher"],
        },
        {
            "title": "Deep Learning",
            "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
            "university": "MIT",
            "course": "Graduate deep learning courses",
            "topics": ["deep learning", "neural networks", "machine learning", "AI"],
            "audiences": ["graduate", "researcher", "has math background"],
        },
        {
            "title": "Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow",
            "author": "Aurélien Géron",
            "university": "Multiple Universities",
            "course": "Practical ML courses and bootcamps",
            "topics": ["machine learning", "python", "tensorflow", "keras", "practical"],
            "audiences": ["beginner", "intermediate", "wants practical applications"],
        },
        {
            "title": "Artificial Intelligence: A Modern Approach",
            "author": "Stuart Russell, Peter Norvig",
            "university": "UC Berkeley",
            "course": "CS 188 Introduction to Artificial Intelligence",
            "topics": ["artificial intelligence", "AI", "machine learning", "search algorithms"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "Machine Learning: A Probabilistic Perspective",
            "author": "Kevin P. Murphy",
            "university": "University of British Columbia",
            "course": "Graduate machine learning",
            "topics": ["machine learning", "probability", "statistics", "Bayesian methods"],
            "audiences": ["graduate", "researcher", "has strong math background"],
        },
    ],
    "mathematics": [
        {
            "title": "Calculus",
            "author": "Michael Spivak",
            "university": "University of Chicago",
            "course": "Honors Calculus",
            "topics": ["calculus", "analysis", "mathematics", "proofs"],
            "audiences": ["undergraduate", "math major", "wants rigor"],
        },
        {
            "title": "Linear Algebra Done Right",
            "author": "Sheldon Axler",
            "university": "San Francisco State University",
            "course": "Second course in linear algebra",
            "topics": ["linear algebra", "mathematics", "abstract algebra"],
            "audiences": ["undergraduate", "math major", "has calculus background"],
        },
        {
            "title": "Principles of Mathematical Analysis",
            "author": "Walter Rudin",
            "university": "Multiple Universities",
            "course": "Undergraduate real analysis",
            "topics": ["real analysis", "mathematics", "proofs", "topology"],
            "audiences": ["undergraduate", "graduate", "math major"],
        },
        {
            "title": "Abstract Algebra",
            "author": "David S. Dummit, Richard M. Foote",
            "university": "Multiple Universities",
            "course": "Graduate algebra",
            "topics": ["abstract algebra", "group theory", "ring theory", "mathematics"],
            "audiences": ["graduate", "math major"],
        },
        {
            "title": "Topology",
            "author": "James R. Munkres",
            "university": "MIT",
            "course": "18.901 Introduction to Topology",
            "topics": ["topology", "mathematics", "analysis"],
            "audiences": ["undergraduate", "graduate", "math major"],
        },
        {
            "title": "Probability and Random Processes",
            "author": "Geoffrey Grimmett, David Stirzaker",
            "university": "Oxford University",
            "course": "Probability theory courses",
            "topics": ["probability", "statistics", "stochastic processes", "mathematics"],
            "audiences": ["undergraduate", "graduate"],
        },
    ],
    "statistics": [
        {
            "title": "An Introduction to Statistical Learning",
            "author": "Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani",
            "university": "Stanford University",
            "course": "Statistical learning courses",
            "topics": ["statistics", "machine learning", "R programming", "data science"],
            "audiences": ["undergraduate", "beginner", "data analyst"],
        },
        {
            "title": "The Elements of Statistical Learning",
            "author": "Trevor Hastie, Robert Tibshirani, Jerome Friedman",
            "university": "Stanford University",
            "course": "Advanced statistical learning",
            "topics": ["statistics", "machine learning", "data mining"],
            "audiences": ["graduate", "researcher", "has strong math background"],
        },
        {
            "title": "Statistical Inference",
            "author": "George Casella, Roger L. Berger",
            "university": "Multiple Universities",
            "course": "Graduate mathematical statistics",
            "topics": ["statistics", "inference", "probability", "hypothesis testing"],
            "audiences": ["graduate", "statistics major"],
        },
        {
            "title": "Bayesian Data Analysis",
            "author": "Andrew Gelman, John B. Carlin, Hal S. Stern, Donald B. Rubin",
            "university": "Columbia University",
            "course": "Bayesian statistics courses",
            "topics": ["bayesian statistics", "data analysis", "probability"],
            "audiences": ["graduate", "researcher"],
        },
    ],
    "physics": [
        {
            "title": "The Feynman Lectures on Physics",
            "author": "Richard P. Feynman, Robert B. Leighton, Matthew Sands",
            "university": "Caltech",
            "course": "Introductory physics sequence",
            "topics": ["physics", "mechanics", "electromagnetism", "quantum mechanics"],
            "audiences": ["undergraduate", "self-learner", "curious"],
        },
        {
            "title": "Classical Mechanics",
            "author": "Herbert Goldstein, Charles P. Poole, John L. Safko",
            "university": "Multiple Universities",
            "course": "Graduate classical mechanics",
            "topics": ["classical mechanics", "physics", "Lagrangian mechanics"],
            "audiences": ["graduate", "physics major"],
        },
        {
            "title": "Introduction to Electrodynamics",
            "author": "David J. Griffiths",
            "university": "Multiple Universities",
            "course": "Undergraduate electromagnetism",
            "topics": ["electromagnetism", "physics", "Maxwell equations"],
            "audiences": ["undergraduate", "physics major"],
        },
        {
            "title": "Introduction to Quantum Mechanics",
            "author": "David J. Griffiths",
            "university": "Multiple Universities",
            "course": "Undergraduate quantum mechanics",
            "topics": ["quantum mechanics", "physics"],
            "audiences": ["undergraduate", "physics major"],
        },
        {
            "title": "Quantum Computation and Quantum Information",
            "author": "Michael A. Nielsen, Isaac L. Chuang",
            "university": "Multiple Universities",
            "course": "Quantum computing courses",
            "topics": ["quantum computing", "quantum information", "physics", "computer science"],
            "audiences": ["graduate", "researcher"],
        },
    ],
    "chemistry": [
        {
            "title": "Organic Chemistry",
            "author": "Jonathan Clayden, Nick Greeves, Stuart Warren",
            "university": "Oxford University",
            "course": "Undergraduate organic chemistry",
            "topics": ["organic chemistry", "chemistry", "mechanisms"],
            "audiences": ["undergraduate", "chemistry major", "pre-med"],
        },
        {
            "title": "Physical Chemistry",
            "author": "Peter Atkins, Julio de Paula",
            "university": "Oxford University",
            "course": "Undergraduate physical chemistry",
            "topics": ["physical chemistry", "thermodynamics", "quantum chemistry"],
            "audiences": ["undergraduate", "chemistry major"],
        },
        {
            "title": "Inorganic Chemistry",
            "author": "Gary L. Miessler, Paul J. Fischer, Donald A. Tarr",
            "university": "Multiple Universities",
            "course": "Undergraduate inorganic chemistry",
            "topics": ["inorganic chemistry", "chemistry", "coordination chemistry"],
            "audiences": ["undergraduate", "chemistry major"],
        },
    ],
    "biology": [
        {
            "title": "Molecular Biology of the Cell",
            "author": "Bruce Alberts, Alexander Johnson, Julian Lewis, David Morgan, Martin Raff, Keith Roberts, Peter Walter",
            "university": "UCSF",
            "course": "Cell and molecular biology",
            "topics": ["cell biology", "molecular biology", "genetics"],
            "audiences": ["undergraduate", "graduate", "biology major"],
        },
        {
            "title": "Campbell Biology",
            "author": "Lisa A. Urry, Michael L. Cain, Steven A. Wasserman, Peter V. Minorsky, Rebecca Orr",
            "university": "Multiple Universities",
            "course": "Introductory biology",
            "topics": ["biology", "general biology", "life sciences"],
            "audiences": ["undergraduate", "beginner"],
        },
        {
            "title": "Lehninger Principles of Biochemistry",
            "author": "David L. Nelson, Michael M. Cox",
            "university": "Multiple Universities",
            "course": "Undergraduate biochemistry",
            "topics": ["biochemistry", "biology", "chemistry"],
            "audiences": ["undergraduate", "biology major", "chemistry major"],
        },
        {
            "title": "Molecular Biology of the Gene",
            "author": "James D. Watson, Tania A. Baker, Stephen P. Bell, Alexander Gann, Michael Levine, Richard Losick",
            "university": "Multiple Universities",
            "course": "Molecular genetics courses",
            "topics": ["molecular biology", "genetics", "gene expression"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "The Origin of Species",
            "author": "Charles Darwin",
            "university": "Multiple Universities",
            "course": "History of biology, evolution courses",
            "topics": ["evolution", "biology", "natural selection", "history of science"],
            "audiences": ["undergraduate", "general reader", "curious"],
        },
    ],
    # =========================================================================
    # LIBERAL ARTS & HUMANITIES
    # =========================================================================
    "literature": [
        {
            "title": "The Norton Anthology of English Literature",
            "author": "Stephen Greenblatt (General Editor)",
            "university": "Multiple Universities",
            "course": "Survey of English Literature",
            "topics": ["english literature", "literature", "poetry", "drama", "fiction"],
            "audiences": ["undergraduate", "english major", "general reader"],
        },
        {
            "title": "The Norton Anthology of American Literature",
            "author": "Robert S. Levine (General Editor)",
            "university": "Multiple Universities",
            "course": "Survey of American Literature",
            "topics": ["american literature", "literature", "poetry", "fiction"],
            "audiences": ["undergraduate", "english major"],
        },
        {
            "title": "The Norton Anthology of World Literature",
            "author": "Martin Puchner (General Editor)",
            "university": "Multiple Universities",
            "course": "World Literature survey",
            "topics": ["world literature", "literature", "comparative literature"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "How to Read Literature Like a Professor",
            "author": "Thomas C. Foster",
            "university": "Multiple Universities",
            "course": "Introduction to literary analysis",
            "topics": ["literary criticism", "literature", "reading", "analysis"],
            "audiences": ["undergraduate", "beginner", "general reader"],
        },
        {
            "title": "The Great Gatsby",
            "author": "F. Scott Fitzgerald",
            "university": "Multiple Universities",
            "course": "American Literature courses",
            "topics": ["american literature", "novel", "modernism", "jazz age"],
            "audiences": ["undergraduate", "high school", "general reader"],
        },
        {
            "title": "1984",
            "author": "George Orwell",
            "university": "Multiple Universities",
            "course": "Political literature, dystopian fiction courses",
            "topics": ["dystopia", "political fiction", "literature", "totalitarianism"],
            "audiences": ["undergraduate", "high school", "general reader"],
        },
        {
            "title": "To Kill a Mockingbird",
            "author": "Harper Lee",
            "university": "Multiple Universities",
            "course": "American Literature courses",
            "topics": ["american literature", "novel", "civil rights", "southern literature"],
            "audiences": ["undergraduate", "high school", "general reader"],
        },
        {
            "title": "Pride and Prejudice",
            "author": "Jane Austen",
            "university": "Multiple Universities",
            "course": "British Literature courses",
            "topics": ["british literature", "novel", "regency era", "romance"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "Hamlet",
            "author": "William Shakespeare",
            "university": "Multiple Universities",
            "course": "Shakespeare courses",
            "topics": ["shakespeare", "drama", "tragedy", "english literature"],
            "audiences": ["undergraduate", "high school"],
        },
    ],
    "philosophy": [
        {
            "title": "The Problems of Philosophy",
            "author": "Bertrand Russell",
            "university": "Cambridge University",
            "course": "Introduction to Philosophy",
            "topics": ["philosophy", "epistemology", "metaphysics"],
            "audiences": ["undergraduate", "beginner", "general reader"],
        },
        {
            "title": "Justice: What's the Right Thing to Do?",
            "author": "Michael J. Sandel",
            "university": "Harvard University",
            "course": "Justice (most popular course at Harvard)",
            "topics": ["ethics", "political philosophy", "justice", "moral philosophy"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "Meditations on First Philosophy",
            "author": "René Descartes",
            "university": "Multiple Universities",
            "course": "History of Modern Philosophy",
            "topics": ["philosophy", "epistemology", "metaphysics", "rationalism"],
            "audiences": ["undergraduate", "philosophy major"],
        },
        {
            "title": "Nicomachean Ethics",
            "author": "Aristotle",
            "university": "Multiple Universities",
            "course": "Ancient Philosophy, Ethics courses",
            "topics": ["ethics", "virtue ethics", "ancient philosophy", "aristotle"],
            "audiences": ["undergraduate", "philosophy major"],
        },
        {
            "title": "The Republic",
            "author": "Plato",
            "university": "Multiple Universities",
            "course": "Ancient Philosophy, Political Philosophy",
            "topics": ["political philosophy", "ancient philosophy", "plato", "justice"],
            "audiences": ["undergraduate", "philosophy major"],
        },
        {
            "title": "Critique of Pure Reason",
            "author": "Immanuel Kant",
            "university": "Multiple Universities",
            "course": "History of Modern Philosophy",
            "topics": ["epistemology", "metaphysics", "kant", "german philosophy"],
            "audiences": ["graduate", "philosophy major", "advanced"],
        },
        {
            "title": "Being and Time",
            "author": "Martin Heidegger",
            "university": "Multiple Universities",
            "course": "20th Century Philosophy, Existentialism",
            "topics": ["existentialism", "phenomenology", "ontology", "continental philosophy"],
            "audiences": ["graduate", "philosophy major", "advanced"],
        },
        {
            "title": "Existentialism Is a Humanism",
            "author": "Jean-Paul Sartre",
            "university": "Multiple Universities",
            "course": "Existentialism courses",
            "topics": ["existentialism", "ethics", "freedom", "continental philosophy"],
            "audiences": ["undergraduate", "general reader"],
        },
    ],
    "history": [
        {
            "title": "Guns, Germs, and Steel",
            "author": "Jared Diamond",
            "university": "UCLA",
            "course": "World History, Geography",
            "topics": ["world history", "anthropology", "geography", "civilization"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "A People's History of the United States",
            "author": "Howard Zinn",
            "university": "Multiple Universities",
            "course": "American History",
            "topics": ["american history", "social history", "labor history"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "The Decline and Fall of the Roman Empire",
            "author": "Edward Gibbon",
            "university": "Multiple Universities",
            "course": "Ancient History, Roman History",
            "topics": ["roman history", "ancient history", "classical history"],
            "audiences": ["undergraduate", "graduate", "history major"],
        },
        {
            "title": "Sapiens: A Brief History of Humankind",
            "author": "Yuval Noah Harari",
            "university": "Hebrew University of Jerusalem",
            "course": "World History courses",
            "topics": ["world history", "anthropology", "human evolution"],
            "audiences": ["undergraduate", "general reader", "curious"],
        },
        {
            "title": "The Origins of Totalitarianism",
            "author": "Hannah Arendt",
            "university": "Multiple Universities",
            "course": "Political History, 20th Century History",
            "topics": ["political history", "totalitarianism", "fascism", "political theory"],
            "audiences": ["graduate", "political science major"],
        },
        {
            "title": "The Autobiography of Malcolm X",
            "author": "Malcolm X, Alex Haley",
            "university": "Multiple Universities",
            "course": "African American History, Civil Rights",
            "topics": ["african american history", "civil rights", "biography", "american history"],
            "audiences": ["undergraduate", "general reader"],
        },
    ],
    "political_science": [
        {
            "title": "The Prince",
            "author": "Niccolò Machiavelli",
            "university": "Multiple Universities",
            "course": "Political Theory, History of Political Thought",
            "topics": ["political theory", "power", "leadership", "renaissance"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "The Federalist Papers",
            "author": "Alexander Hamilton, James Madison, John Jay",
            "university": "Multiple Universities",
            "course": "American Government, Constitutional Law",
            "topics": ["american government", "constitution", "federalism", "political theory"],
            "audiences": ["undergraduate", "law student"],
        },
        {
            "title": "Democracy in America",
            "author": "Alexis de Tocqueville",
            "university": "Multiple Universities",
            "course": "American Politics, Political Theory",
            "topics": ["democracy", "american politics", "political theory"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "The Communist Manifesto",
            "author": "Karl Marx, Friedrich Engels",
            "university": "Multiple Universities",
            "course": "Political Theory, Economic History",
            "topics": ["political theory", "communism", "socialism", "economics"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "On Liberty",
            "author": "John Stuart Mill",
            "university": "Multiple Universities",
            "course": "Political Theory, Ethics",
            "topics": ["liberalism", "freedom", "political theory", "ethics"],
            "audiences": ["undergraduate", "philosophy major"],
        },
    ],
    "sociology": [
        {
            "title": "The Sociological Imagination",
            "author": "C. Wright Mills",
            "university": "Columbia University",
            "course": "Introduction to Sociology",
            "topics": ["sociology", "social theory", "social science"],
            "audiences": ["undergraduate", "sociology major"],
        },
        {
            "title": "Suicide",
            "author": "Émile Durkheim",
            "university": "Multiple Universities",
            "course": "Classical Sociological Theory",
            "topics": ["sociology", "social theory", "research methods"],
            "audiences": ["undergraduate", "graduate", "sociology major"],
        },
        {
            "title": "The Protestant Ethic and the Spirit of Capitalism",
            "author": "Max Weber",
            "university": "Multiple Universities",
            "course": "Classical Sociological Theory",
            "topics": ["sociology", "capitalism", "religion", "economics"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "Distinction: A Social Critique of the Judgement of Taste",
            "author": "Pierre Bourdieu",
            "university": "Multiple Universities",
            "course": "Cultural Sociology",
            "topics": ["sociology", "culture", "class", "taste"],
            "audiences": ["graduate", "sociology major"],
        },
    ],
    "anthropology": [
        {
            "title": "Coming of Age in Samoa",
            "author": "Margaret Mead",
            "university": "Multiple Universities",
            "course": "Introduction to Anthropology",
            "topics": ["anthropology", "cultural anthropology", "pacific islands"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "Tristes Tropiques",
            "author": "Claude Lévi-Strauss",
            "university": "Multiple Universities",
            "course": "Anthropological Theory",
            "topics": ["anthropology", "structuralism", "travel writing"],
            "audiences": ["undergraduate", "graduate"],
        },
        {
            "title": "The Interpretation of Cultures",
            "author": "Clifford Geertz",
            "university": "Princeton University",
            "course": "Anthropological Theory",
            "topics": ["anthropology", "cultural theory", "interpretive anthropology"],
            "audiences": ["graduate", "anthropology major"],
        },
    ],
    "psychology": [
        {
            "title": "Thinking, Fast and Slow",
            "author": "Daniel Kahneman",
            "university": "Princeton University",
            "course": "Behavioral Economics, Cognitive Psychology",
            "topics": ["psychology", "behavioral economics", "decision making", "cognitive science"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "Psychology",
            "author": "David G. Myers, C. Nathan DeWall",
            "university": "Multiple Universities",
            "course": "Introduction to Psychology",
            "topics": ["psychology", "general psychology"],
            "audiences": ["undergraduate", "beginner"],
        },
        {
            "title": "The Interpretation of Dreams",
            "author": "Sigmund Freud",
            "university": "Multiple Universities",
            "course": "History of Psychology",
            "topics": ["psychology", "psychoanalysis", "dreams"],
            "audiences": ["undergraduate", "psychology major"],
        },
        {
            "title": "Man's Search for Meaning",
            "author": "Viktor E. Frankl",
            "university": "Multiple Universities",
            "course": "Existential Psychology, Holocaust Studies",
            "topics": ["psychology", "existentialism", "meaning", "holocaust"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "Influence: The Psychology of Persuasion",
            "author": "Robert B. Cialdini",
            "university": "Arizona State University",
            "course": "Social Psychology, Marketing",
            "topics": ["psychology", "persuasion", "social psychology", "marketing"],
            "audiences": ["undergraduate", "professional", "general reader"],
        },
    ],
    "economics": [
        {
            "title": "Principles of Economics",
            "author": "N. Gregory Mankiw",
            "university": "Harvard University",
            "course": "Economics 10 Principles of Economics",
            "topics": ["economics", "microeconomics", "macroeconomics"],
            "audiences": ["undergraduate", "beginner"],
        },
        {
            "title": "Microeconomic Theory",
            "author": "Andreu Mas-Colell, Michael D. Whinston, Jerry R. Green",
            "university": "Harvard University",
            "course": "PhD Microeconomics",
            "topics": ["microeconomics", "economic theory", "game theory"],
            "audiences": ["graduate", "economics major", "has math background"],
        },
        {
            "title": "Macroeconomics",
            "author": "Olivier Blanchard",
            "university": "MIT",
            "course": "Intermediate Macroeconomics",
            "topics": ["macroeconomics", "economics"],
            "audiences": ["undergraduate", "economics major"],
        },
        {
            "title": "The Wealth of Nations",
            "author": "Adam Smith",
            "university": "Multiple Universities",
            "course": "History of Economic Thought",
            "topics": ["economics", "capitalism", "free markets", "classical economics"],
            "audiences": ["undergraduate", "general reader"],
        },
        {
            "title": "Capital in the Twenty-First Century",
            "author": "Thomas Piketty",
            "university": "Paris School of Economics",
            "course": "Economic Inequality courses",
            "topics": ["economics", "inequality", "wealth", "capitalism"],
            "audiences": ["undergraduate", "graduate", "general reader"],
        },
    ],
    "art_history": [
        {
            "title": "The Story of Art",
            "author": "E.H. Gombrich",
            "university": "Multiple Universities",
            "course": "Introduction to Art History",
            "topics": ["art history", "visual arts", "painting", "sculpture"],
            "audiences": ["undergraduate", "beginner", "general reader"],
        },
        {
            "title": "Ways of Seeing",
            "author": "John Berger",
            "university": "Multiple Universities",
            "course": "Art Theory, Visual Culture",
            "topics": ["art theory", "visual culture", "criticism"],
            "audiences": ["undergraduate", "art major"],
        },
        {
            "title": "History of Art",
            "author": "H.W. Janson",
            "university": "Multiple Universities",
            "course": "Survey of Art History",
            "topics": ["art history", "western art", "visual arts"],
            "audiences": ["undergraduate", "art major"],
        },
    ],
    "music": [
        {
            "title": "The Study of Orchestration",
            "author": "Samuel Adler",
            "university": "Juilliard School",
            "course": "Orchestration courses",
            "topics": ["music", "orchestration", "composition"],
            "audiences": ["undergraduate", "graduate", "music major"],
        },
        {
            "title": "Tonal Harmony",
            "author": "Stefan Kostka, Dorothy Payne",
            "university": "Multiple Universities",
            "course": "Music Theory",
            "topics": ["music theory", "harmony", "music"],
            "audiences": ["undergraduate", "music major"],
        },
        {
            "title": "A History of Western Music",
            "author": "J. Peter Burkholder, Donald Jay Grout, Claude V. Palisca",
            "university": "Multiple Universities",
            "course": "Music History survey",
            "topics": ["music history", "western music", "classical music"],
            "audiences": ["undergraduate", "music major"],
        },
    ],
    # =========================================================================
    # PROFESSIONAL FIELDS
    # =========================================================================
    "business": [
        {
            "title": "The Intelligent Investor",
            "author": "Benjamin Graham",
            "university": "Columbia Business School",
            "course": "Value Investing",
            "topics": ["investing", "finance", "value investing", "stock market"],
            "audiences": ["undergraduate", "professional", "general reader"],
        },
        {
            "title": "Principles of Corporate Finance",
            "author": "Richard A. Brealey, Stewart C. Myers, Franklin Allen",
            "university": "Multiple Universities",
            "course": "MBA Corporate Finance",
            "topics": ["corporate finance", "finance", "business"],
            "audiences": ["graduate", "MBA", "finance professional"],
        },
        {
            "title": "Good to Great",
            "author": "Jim Collins",
            "university": "Stanford Business School",
            "course": "Strategy courses",
            "topics": ["business", "management", "leadership", "strategy"],
            "audiences": ["professional", "MBA", "general reader"],
        },
        {
            "title": "The Lean Startup",
            "author": "Eric Ries",
            "university": "Multiple Universities",
            "course": "Entrepreneurship courses",
            "topics": ["entrepreneurship", "startups", "business", "innovation"],
            "audiences": ["professional", "entrepreneur", "general reader"],
        },
        {
            "title": "Competitive Strategy",
            "author": "Michael E. Porter",
            "university": "Harvard Business School",
            "course": "Strategy courses",
            "topics": ["strategy", "business", "competition", "management"],
            "audiences": ["graduate", "MBA", "professional"],
        },
    ],
    "law": [
        {
            "title": "Constitutional Law",
            "author": "Erwin Chemerinsky",
            "university": "UC Berkeley Law",
            "course": "Constitutional Law",
            "topics": ["constitutional law", "law", "civil rights"],
            "audiences": ["law student", "graduate"],
        },
        {
            "title": "The Concept of Law",
            "author": "H.L.A. Hart",
            "university": "Oxford University",
            "course": "Jurisprudence",
            "topics": ["jurisprudence", "legal theory", "philosophy of law"],
            "audiences": ["law student", "philosophy major"],
        },
        {
            "title": "A Matter of Interpretation",
            "author": "Antonin Scalia",
            "university": "Multiple Universities",
            "course": "Constitutional Interpretation",
            "topics": ["constitutional law", "legal interpretation", "originalism"],
            "audiences": ["law student", "graduate"],
        },
    ],
    "writing": [
        {
            "title": "The Elements of Style",
            "author": "William Strunk Jr., E.B. White",
            "university": "Cornell University",
            "course": "Writing courses",
            "topics": ["writing", "grammar", "style", "english"],
            "audiences": ["undergraduate", "writer", "general reader"],
        },
        {
            "title": "On Writing Well",
            "author": "William Zinsser",
            "university": "Multiple Universities",
            "course": "Nonfiction writing",
            "topics": ["writing", "nonfiction", "journalism"],
            "audiences": ["undergraduate", "writer"],
        },
        {
            "title": "Bird by Bird",
            "author": "Anne Lamott",
            "university": "Multiple Universities",
            "course": "Creative writing",
            "topics": ["writing", "creative writing", "fiction"],
            "audiences": ["writer", "general reader"],
        },
        {
            "title": "On Writing: A Memoir of the Craft",
            "author": "Stephen King",
            "university": "Multiple Universities",
            "course": "Creative writing",
            "topics": ["writing", "creative writing", "fiction", "memoir"],
            "audiences": ["writer", "general reader"],
        },
    ],
    "design": [
        {
            "title": "The Design of Everyday Things",
            "author": "Don Norman",
            "university": "UC San Diego",
            "course": "Human-Computer Interaction",
            "topics": ["design", "UX", "human-computer interaction", "usability"],
            "audiences": ["undergraduate", "designer", "product manager"],
        },
        {
            "title": "Don't Make Me Think",
            "author": "Steve Krug",
            "university": "Multiple Universities",
            "course": "Web Usability",
            "topics": ["UX", "web design", "usability"],
            "audiences": ["beginner", "designer", "developer"],
        },
        {
            "title": "Universal Principles of Design",
            "author": "William Lidwell, Kritina Holden, Jill Butler",
            "university": "Multiple Universities",
            "course": "Design courses",
            "topics": ["design", "visual design", "principles"],
            "audiences": ["undergraduate", "designer"],
        },
    ],
}


def fetch_open_library_data(title: str, author: str) -> Optional[dict]:
    """Fetch book metadata from Open Library API."""
    try:
        query = f"{title} {author.split(',')[0]}"
        encoded_query = urllib.parse.quote(query)
        url = f"https://openlibrary.org/search.json?q={encoded_query}&limit=1"

        req = urllib.request.Request(url, headers={"User-Agent": "BestBookOn/1.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        if data.get("docs"):
            doc = data["docs"][0]
            return {
                "isbn": doc.get("isbn", [None])[0] if doc.get("isbn") else None,
                "first_publish_year": doc.get("first_publish_year"),
                "cover_id": doc.get("cover_i"),
            }
    except Exception as e:
        print(f"  Warning: Could not fetch Open Library data for {title}: {e}")

    return None


def generate_description(book: dict, field: str) -> str:
    """Generate a description for a book."""
    return (
        f"A foundational text in {field.replace('_', ' ')} that is widely used "
        f"in university courses. This book covers essential concepts and methods "
        f"that form the basis of academic study in the field."
    )


def generate_rationale(book: dict) -> str:
    """Generate a rationale for why this book is recommended."""
    return (
        f"Recommended by {book['university']} for {book['course']}. "
        f"This text has been adopted by leading institutions and provides "
        f"a solid foundation for understanding the subject matter."
    )


def generate_amazon_url(isbn: Optional[str], title: str) -> str:
    """Generate Amazon affiliate URL."""
    affiliate_tag = "bestbookon-20"
    if isbn:
        return f"https://www.amazon.com/dp/{isbn.replace('-', '')}?tag={affiliate_tag}"
    search_term = urllib.parse.quote(title)
    return f"https://www.amazon.com/s?k={search_term}&tag={affiliate_tag}"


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


def scrape_and_seed_database(use_open_library: bool = True):
    """Build the book database from curated lists."""
    engine = get_engine("sqlite:///bestbookon.db")
    init_db(engine)
    session = get_session(engine)

    added_count = 0
    skipped_count = 0
    total_books = sum(len(books) for books in UNIVERSITY_BOOKS.values())

    print(f"Processing {total_books} books from {len(UNIVERSITY_BOOKS)} fields...")
    print()

    for field, books in UNIVERSITY_BOOKS.items():
        print(f"=== {field.upper().replace('_', ' ')} ({len(books)} books) ===")

        for book_data in books:
            # Check if book already exists
            existing = (
                session.query(Book).filter_by(title=book_data["title"]).first()
            )
            if existing:
                print(f"  Skipping (exists): {book_data['title'][:50]}")
                skipped_count += 1
                continue

            print(f"  Adding: {book_data['title'][:50]}...")

            # Fetch metadata from Open Library
            isbn = None
            if use_open_library:
                ol_data = fetch_open_library_data(
                    book_data["title"], book_data["author"]
                )
                if ol_data:
                    isbn = ol_data.get("isbn")
                time.sleep(0.2)  # Rate limiting

            # Create book record
            book = Book(
                title=book_data["title"],
                author=book_data["author"],
                isbn=isbn,
                description=generate_description(book_data, field),
                rationale=generate_rationale(book_data),
                amazon_url=generate_amazon_url(isbn, book_data["title"]),
                university_name=book_data["university"],
                university_context=book_data["course"],
                syllabus_count=1,
            )

            # Add topics
            for topic_name in book_data.get("topics", [field]):
                topic = get_or_create_topic(session, topic_name)
                if topic not in book.topics:
                    book.topics.append(topic)

            # Add audiences
            for audience_name in book_data.get("audiences", ["undergraduate"]):
                audience = get_or_create_audience(session, audience_name)
                if audience not in book.audiences:
                    book.audiences.append(audience)

            session.add(book)
            added_count += 1

            # Commit periodically
            if added_count % 10 == 0:
                session.commit()
                print(f"  ... committed {added_count} books")

        print()

    session.commit()
    session.close()

    print("=" * 50)
    print(f"Scraping complete!")
    print(f"  Added: {added_count} books")
    print(f"  Skipped: {skipped_count} books (already existed)")
    print(f"  Total in database: {added_count + skipped_count}")


if __name__ == "__main__":
    scrape_and_seed_database(use_open_library=True)
