/**
 * BestBookOn - Books Database
 *
 * Sample database of book recommendations sourced from university syllabi
 * and professional training programs.
 *
 * Each book entry contains:
 * - title: Book title
 * - author: Author name(s)
 * - description: Brief description of the book's content
 * - topics: Array of topics/keywords the book covers
 * - audienceLevels: Array of audience descriptors (beginner, intermediate, etc.)
 * - universitySource: Object with institution name and context
 * - rationale: Why this book is recommended
 * - amazonAffiliateUrl: Placeholder for Amazon affiliate link
 */

const BOOKS_DATABASE = [
  // Computer Science & Programming
  {
    id: 1,
    title: "Introduction to Algorithms",
    author: "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
    description: "The definitive guide to algorithms, covering a broad range of algorithms in depth while making their design and analysis accessible to all levels of readers.",
    topics: ["algorithms", "computer science", "data structures", "programming", "software engineering"],
    audienceLevels: ["undergraduate", "graduate", "has programming experience", "wants comprehensive coverage"],
    universitySource: {
      name: "MIT",
      context: "Core textbook for MIT's Introduction to Algorithms course (6.006) and used by hundreds of universities worldwide."
    },
    rationale: "Known as 'CLRS' in the field, this book sets the standard for algorithm education. Its mathematical rigor combined with practical examples makes it invaluable for anyone serious about computer science.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/026204630X?tag=bestbookon-20"
  },
  {
    id: 2,
    title: "Structure and Interpretation of Computer Programs",
    author: "Harold Abelson, Gerald Jay Sussman",
    description: "A foundational text that teaches fundamental principles of computer programming using Scheme, emphasizing abstraction and computational thinking.",
    topics: ["programming", "computer science", "abstraction", "functional programming", "scheme", "lisp"],
    audienceLevels: ["beginner", "wants to think like a programmer", "interested in fundamentals"],
    universitySource: {
      name: "MIT",
      context: "The legendary textbook for MIT's introductory computer science course for over 25 years."
    },
    rationale: "SICP transforms how you think about computation. Rather than teaching a language, it teaches you to think like a computer scientist.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0262510871?tag=bestbookon-20"
  },
  {
    id: 3,
    title: "Clean Code: A Handbook of Agile Software Craftsmanship",
    author: "Robert C. Martin",
    description: "Practical guide to writing readable, maintainable code with concrete examples of good and bad practices.",
    topics: ["programming", "software engineering", "code quality", "best practices", "refactoring"],
    audienceLevels: ["intermediate", "professional", "wants practical applications", "working programmer"],
    universitySource: {
      name: "Carnegie Mellon University",
      context: "Widely used in software engineering courses and professional development programs."
    },
    rationale: "This book bridges the gap between academic programming and professional software development. Essential reading for anyone who wants to write code that others can understand and maintain.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0132350882?tag=bestbookon-20"
  },

  // Machine Learning & AI
  {
    id: 4,
    title: "Pattern Recognition and Machine Learning",
    author: "Christopher M. Bishop",
    description: "Comprehensive introduction to the fields of pattern recognition and machine learning, covering probability distributions, linear models, neural networks, and more.",
    topics: ["machine learning", "artificial intelligence", "pattern recognition", "neural networks", "statistics", "data science"],
    audienceLevels: ["graduate", "has math background", "wants theoretical foundation", "researcher"],
    universitySource: {
      name: "Stanford University",
      context: "Standard graduate-level textbook for machine learning courses at top research universities."
    },
    rationale: "Bishop's book provides the mathematical foundations needed to truly understand modern machine learning. It's the bridge between textbook ML and research-level understanding.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0387310738?tag=bestbookon-20"
  },
  {
    id: 5,
    title: "Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow",
    author: "Aurélien Géron",
    description: "Practical guide to machine learning using Python's most popular frameworks, with hands-on examples and real-world projects.",
    topics: ["machine learning", "python", "tensorflow", "keras", "deep learning", "data science", "practical"],
    audienceLevels: ["beginner", "intermediate", "wants practical applications", "python programmer"],
    universitySource: {
      name: "UC Berkeley",
      context: "Recommended supplementary text for practical ML courses and bootcamps worldwide."
    },
    rationale: "If you want to actually build ML systems rather than just understand the theory, this is your book. It takes you from zero to deploying models in production.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/1492032646?tag=bestbookon-20"
  },

  // Economics
  {
    id: 6,
    title: "Principles of Economics",
    author: "N. Gregory Mankiw",
    description: "The most widely used economics textbook, covering both microeconomics and macroeconomics with clear explanations and real-world applications.",
    topics: ["economics", "microeconomics", "macroeconomics", "business", "policy"],
    audienceLevels: ["beginner", "undergraduate", "complete beginner", "wants broad overview"],
    universitySource: {
      name: "Harvard University",
      context: "Written by a Harvard professor and former chairman of the Council of Economic Advisers, used in introductory economics courses globally."
    },
    rationale: "Mankiw's textbook is the gold standard for introductory economics. It explains complex concepts through everyday examples and builds intuition before diving into graphs and equations.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0357038312?tag=bestbookon-20"
  },
  {
    id: 7,
    title: "Microeconomic Theory",
    author: "Andreu Mas-Colell, Michael D. Whinston, Jerry R. Green",
    description: "The definitive graduate-level treatment of microeconomic theory, covering consumer theory, producer theory, market equilibrium, and game theory.",
    topics: ["microeconomics", "economics", "game theory", "economic theory", "graduate economics"],
    audienceLevels: ["graduate", "has math background", "economics major", "researcher"],
    universitySource: {
      name: "Harvard University",
      context: "The standard PhD-level microeconomics textbook at virtually every top economics department."
    },
    rationale: "Known as 'MWG', this is the book that trains professional economists. It's mathematically rigorous and comprehensive—if you master it, you can read any economics paper.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0195073401?tag=bestbookon-20"
  },

  // Physics
  {
    id: 8,
    title: "The Feynman Lectures on Physics",
    author: "Richard P. Feynman, Robert B. Leighton, Matthew Sands",
    description: "Legendary physics lectures covering mechanics, electromagnetism, and quantum mechanics, known for their clarity and physical insight.",
    topics: ["physics", "mechanics", "electromagnetism", "quantum mechanics", "science"],
    audienceLevels: ["undergraduate", "beginner", "curious", "wants intuition", "self-learner"],
    universitySource: {
      name: "Caltech",
      context: "Originally delivered at Caltech, these lectures have become perhaps the most famous physics textbook ever written."
    },
    rationale: "Feynman had a unique gift for explaining complex physics with intuition and humor. These lectures don't just teach physics—they teach you how to think about the physical world.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0465024939?tag=bestbookon-20"
  },
  {
    id: 9,
    title: "Classical Mechanics",
    author: "Herbert Goldstein, Charles P. Poole, John L. Safko",
    description: "Advanced treatment of classical mechanics including Lagrangian and Hamiltonian formulations, essential for graduate physics.",
    topics: ["physics", "classical mechanics", "mechanics", "theoretical physics"],
    audienceLevels: ["graduate", "advanced undergraduate", "physics major", "has calculus background"],
    universitySource: {
      name: "Princeton University",
      context: "The standard graduate classical mechanics text used at virtually all physics PhD programs."
    },
    rationale: "Goldstein bridges undergraduate and graduate physics. Its treatment of analytical mechanics provides the foundation for quantum mechanics and field theory.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0201657023?tag=bestbookon-20"
  },

  // Chemistry
  {
    id: 10,
    title: "Organic Chemistry",
    author: "Jonathan Clayden, Nick Greeves, Stuart Warren",
    description: "Modern, mechanistic approach to organic chemistry that emphasizes understanding over memorization.",
    topics: ["organic chemistry", "chemistry", "biochemistry", "pre-med", "science"],
    audienceLevels: ["undergraduate", "pre-med", "chemistry major", "wants deep understanding"],
    universitySource: {
      name: "Oxford University",
      context: "Written by Oxford faculty, this has become the preferred organic chemistry text at many top institutions."
    },
    rationale: "Unlike texts that emphasize memorization, Clayden teaches you to predict reactions by understanding mechanisms. It's longer but you actually learn less by rote.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0199270293?tag=bestbookon-20"
  },

  // Mathematics
  {
    id: 11,
    title: "Calculus",
    author: "Michael Spivak",
    description: "Rigorous introduction to single-variable calculus that develops the subject from first principles with careful proofs.",
    topics: ["calculus", "mathematics", "analysis", "proofs"],
    audienceLevels: ["undergraduate", "math major", "wants rigor", "interested in proofs"],
    universitySource: {
      name: "University of Chicago",
      context: "Used in honors calculus courses for students intending to major in mathematics."
    },
    rationale: "Spivak's Calculus is where mathematicians learn calculus. It's challenging but transforms your understanding from computational to conceptual.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0914098918?tag=bestbookon-20"
  },
  {
    id: 12,
    title: "Linear Algebra Done Right",
    author: "Sheldon Axler",
    description: "A different approach to linear algebra that emphasizes linear maps over matrices and determinants, building deeper understanding.",
    topics: ["linear algebra", "mathematics", "algebra", "proofs"],
    audienceLevels: ["undergraduate", "math major", "has calculus background", "wants theoretical understanding"],
    universitySource: {
      name: "San Francisco State University / UC Berkeley",
      context: "Widely adopted for second courses in linear algebra at universities emphasizing mathematical maturity."
    },
    rationale: "Axler's approach revolutionized how linear algebra is taught. By delaying determinants, it builds intuition about the geometry of linear transformations.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/3319110799?tag=bestbookon-20"
  },

  // Statistics
  {
    id: 13,
    title: "An Introduction to Statistical Learning",
    author: "Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani",
    description: "Accessible introduction to statistical learning methods with applications in R, covering regression, classification, resampling, and more.",
    topics: ["statistics", "machine learning", "data science", "R programming", "statistical learning"],
    audienceLevels: ["beginner", "undergraduate", "wants practical applications", "data analyst"],
    universitySource: {
      name: "Stanford University",
      context: "Written by Stanford statistics faculty as an accessible version of their advanced text, now used in data science programs worldwide."
    },
    rationale: "ISLR bridges statistics and machine learning in an accessible way. It's free online and perfect for anyone wanting to understand the statistical foundations of data science.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/1461471370?tag=bestbookon-20"
  },

  // Biology
  {
    id: 14,
    title: "Molecular Biology of the Cell",
    author: "Bruce Alberts, Alexander Johnson, Julian Lewis, David Morgan, Martin Raff, Keith Roberts, Peter Walter",
    description: "Comprehensive cell biology textbook covering molecular biology, genetics, and cellular processes with stunning illustrations.",
    topics: ["biology", "cell biology", "molecular biology", "genetics", "biochemistry"],
    audienceLevels: ["undergraduate", "graduate", "biology major", "pre-med"],
    universitySource: {
      name: "University of California, San Francisco",
      context: "The standard cell biology text used in biology and medical programs at universities worldwide."
    },
    rationale: "Known simply as 'Alberts', this book sets the standard for how molecular biology should be taught. Its illustrations alone are worth the price.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0393884821?tag=bestbookon-20"
  },

  // Psychology
  {
    id: 15,
    title: "Thinking, Fast and Slow",
    author: "Daniel Kahneman",
    description: "Nobel laureate's exploration of the two systems that drive how we think: fast, intuitive thinking and slow, deliberate thinking.",
    topics: ["psychology", "behavioral economics", "decision making", "cognitive science", "thinking"],
    audienceLevels: ["beginner", "general reader", "curious", "interested in self-improvement"],
    universitySource: {
      name: "Princeton University",
      context: "Written by Princeton professor and Nobel laureate, widely assigned in psychology and behavioral economics courses."
    },
    rationale: "Kahneman's work revolutionized our understanding of human judgment and decision-making. Essential reading for understanding your own mind.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0374533555?tag=bestbookon-20"
  },

  // Philosophy
  {
    id: 16,
    title: "The Problems of Philosophy",
    author: "Bertrand Russell",
    description: "Clear and accessible introduction to the central problems of philosophy by one of the 20th century's greatest philosophers.",
    topics: ["philosophy", "epistemology", "metaphysics", "logic", "thinking"],
    audienceLevels: ["beginner", "complete beginner", "curious", "wants broad overview"],
    universitySource: {
      name: "Cambridge University",
      context: "A classic introduction to philosophy still widely assigned in introductory philosophy courses."
    },
    rationale: "Russell writes with unmatched clarity. This short book tackles the biggest questions in philosophy in a way anyone can understand.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/1603864261?tag=bestbookon-20"
  },

  // Business & Finance
  {
    id: 17,
    title: "The Intelligent Investor",
    author: "Benjamin Graham",
    description: "The definitive book on value investing, teaching principles of sound investment that have stood the test of time.",
    topics: ["investing", "finance", "business", "value investing", "stock market"],
    audienceLevels: ["beginner", "intermediate", "wants practical applications", "individual investor"],
    universitySource: {
      name: "Columbia Business School",
      context: "Written by the father of value investing and Warren Buffett's mentor at Columbia."
    },
    rationale: "Warren Buffett calls this 'the best book about investing ever written.' Its principles of margin of safety and Mr. Market remain timeless.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0060555661?tag=bestbookon-20"
  },

  // Writing
  {
    id: 18,
    title: "The Elements of Style",
    author: "William Strunk Jr., E.B. White",
    description: "The classic guide to writing clear, concise English prose, covering grammar, composition, and style.",
    topics: ["writing", "english", "grammar", "style", "communication"],
    audienceLevels: ["beginner", "intermediate", "writer", "wants to improve writing"],
    universitySource: {
      name: "Cornell University",
      context: "Originally written by Cornell professor William Strunk, it remains the most assigned writing guide in American colleges."
    },
    rationale: "In under 100 pages, Strunk and White teach more about good writing than most semester-long courses. Every writer should own and reread this book.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/020530902X?tag=bestbookon-20"
  },

  // Design
  {
    id: 19,
    title: "The Design of Everyday Things",
    author: "Don Norman",
    description: "Foundational text on human-centered design, explaining why some products satisfy users while others frustrate them.",
    topics: ["design", "user experience", "UX", "product design", "human-computer interaction"],
    audienceLevels: ["beginner", "designer", "product manager", "wants to understand design"],
    universitySource: {
      name: "UC San Diego",
      context: "Written by UCSD cognitive scientist, this is the foundational text for UX design education worldwide."
    },
    rationale: "Norman's insights about affordances and human-centered design changed how we think about product design. Essential for anyone building things people use.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0465050654?tag=bestbookon-20"
  },

  // History
  {
    id: 20,
    title: "Guns, Germs, and Steel",
    author: "Jared Diamond",
    description: "Pulitzer Prize-winning analysis of why some civilizations conquered others, examining geography, biology, and technology's roles in human history.",
    topics: ["history", "anthropology", "civilization", "world history", "geography"],
    audienceLevels: ["beginner", "general reader", "curious", "wants broad overview"],
    universitySource: {
      name: "UCLA",
      context: "Written by UCLA professor, widely assigned in world history and anthropology courses."
    },
    rationale: "Diamond tackles one of history's biggest questions with scientific rigor. It fundamentally changes how you think about why the world is the way it is.",
    amazonAffiliateUrl: "https://www.amazon.com/dp/0393354326?tag=bestbookon-20"
  }
];

// Export for use in app.js
if (typeof module !== 'undefined' && module.exports) {
  module.exports = BOOKS_DATABASE;
}
