/**
 * BestBookOn - Main Application JavaScript
 *
 * Handles search functionality and renders book recommendations
 * based on user input for topic and audience.
 *
 * Supports both:
 * - Backend API mode (when API is available)
 * - Fallback to local data (when API is unavailable)
 */

(function() {
  'use strict';

  // Configuration
  const API_BASE_URL = 'http://localhost:8000/api';
  let useBackendApi = true;

  // DOM Elements
  const topicInput = document.getElementById('topic-input');
  const audienceInput = document.getElementById('audience-input');
  const searchButton = document.getElementById('search-button');
  const resultsSection = document.getElementById('results');
  const resultsDescription = document.getElementById('results-description');
  const bookResultsContainer = document.getElementById('book-results');

  /**
   * Checks if the backend API is available.
   *
   * @returns {Promise<boolean>} True if API is available.
   */
  async function checkApiAvailability() {
    try {
      const response = await fetch(`${API_BASE_URL.replace('/api', '')}/`, {
        method: 'GET',
        signal: AbortSignal.timeout(2000),
      });
      return response.ok;
    } catch (error) {
      console.log('Backend API not available, using local data');
      return false;
    }
  }

  /**
   * Searches books using the backend API.
   *
   * @param {string} topic - The topic to search for.
   * @param {string} audience - The audience description.
   * @returns {Promise<Array>} Array of matching books.
   */
  async function searchBooksApi(topic, audience) {
    const params = new URLSearchParams({ topic });
    if (audience) {
      params.append('audience', audience);
    }

    const response = await fetch(`${API_BASE_URL}/search?${params}`);

    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }

    const data = await response.json();
    return data.books;
  }

  /**
   * Normalizes a string for search comparison.
   * Converts to lowercase and removes extra whitespace.
   *
   * @param {string} str - The string to normalize.
   * @returns {string} The normalized string.
   */
  function normalizeString(str) {
    return str.toLowerCase().trim().replace(/\s+/g, ' ');
  }

  /**
   * Calculates a relevance score for a book based on the search query.
   * Used for local search fallback.
   *
   * @param {Object} book - The book object to score.
   * @param {string} topicQuery - The normalized topic search query.
   * @param {string} audienceQuery - The normalized audience search query.
   * @returns {number} The relevance score (higher is more relevant).
   */
  function calculateRelevanceScore(book, topicQuery, audienceQuery) {
    let score = 0;
    const topicWords = topicQuery.split(' ').filter(word => word.length > 2);
    const audienceWords = audienceQuery.split(' ').filter(word => word.length > 2);

    // Check title match (highest weight)
    const normalizedTitle = normalizeString(book.title);
    topicWords.forEach(word => {
      if (normalizedTitle.includes(word)) {
        score += 10;
      }
    });

    // Check topic tags match (high weight)
    book.topics.forEach(topic => {
      const normalizedTopic = normalizeString(topic);
      topicWords.forEach(word => {
        if (normalizedTopic.includes(word) || word.includes(normalizedTopic)) {
          score += 8;
        }
      });
    });

    // Check description match (medium weight)
    const normalizedDescription = normalizeString(book.description);
    topicWords.forEach(word => {
      if (normalizedDescription.includes(word)) {
        score += 3;
      }
    });

    // Check audience level match (medium-high weight)
    if (audienceQuery) {
      book.audienceLevels.forEach(level => {
        const normalizedLevel = normalizeString(level);
        audienceWords.forEach(word => {
          if (normalizedLevel.includes(word) || word.includes(normalizedLevel)) {
            score += 6;
          }
        });
        // Direct phrase matching
        if (audienceQuery.includes(normalizedLevel)) {
          score += 8;
        }
      });

      // Check rationale for audience keywords
      const normalizedRationale = normalizeString(book.rationale);
      audienceWords.forEach(word => {
        if (normalizedRationale.includes(word)) {
          score += 2;
        }
      });
    }

    return score;
  }

  /**
   * Searches books using local data (fallback).
   *
   * @param {string} topic - The topic to search for.
   * @param {string} audience - The audience description.
   * @returns {Array} Array of matching books sorted by relevance.
   */
  function searchBooksLocal(topic, audience) {
    // Check if local data is available
    if (typeof BOOKS_DATABASE === 'undefined') {
      console.error('Local books database not loaded');
      return [];
    }

    const normalizedTopic = normalizeString(topic);
    const normalizedAudience = normalizeString(audience);

    // Score all books
    const scoredBooks = BOOKS_DATABASE.map(book => ({
      book: book,
      score: calculateRelevanceScore(book, normalizedTopic, normalizedAudience)
    }));

    // Filter out books with zero score and sort by relevance
    return scoredBooks
      .filter(item => item.score > 0)
      .sort((a, b) => b.score - a.score)
      .map(item => item.book);
  }

  /**
   * Creates the HTML for a single book card.
   *
   * @param {Object} book - The book object to render.
   * @returns {string} HTML string for the book card.
   */
  function createBookCard(book) {
    const audienceText = book.audienceLevels.slice(0, 3).join(', ');
    const amazonUrl = book.amazonUrl || book.amazonAffiliateUrl || '#';

    return `
      <article class="book-card">
        <div class="book-card-content">
          <div class="book-university-tag">
            <span>🎓</span>
            <span>${escapeHtml(book.universitySource.name)}</span>
          </div>
          <h3 class="book-title">${escapeHtml(book.title)}</h3>
          <p class="book-author">by ${escapeHtml(book.author)}</p>
          <p class="book-description">${escapeHtml(book.description)}</p>
          <div class="book-rationale">
            <p class="book-rationale-label">Why We Recommend It</p>
            <p class="book-rationale-text">${escapeHtml(book.rationale)}</p>
          </div>
          <p class="book-audience">
            <strong>Best for:</strong> ${escapeHtml(audienceText)}
          </p>
          <a href="${escapeHtml(amazonUrl)}"
             class="book-cta"
             target="_blank"
             rel="noopener noreferrer">
            View on Amazon
          </a>
        </div>
      </article>
    `;
  }

  /**
   * Creates HTML for the no results state.
   *
   * @param {string} topic - The search topic.
   * @returns {string} HTML string for no results message.
   */
  function createNoResultsHtml(topic) {
    return `
      <div class="no-results">
        <div class="no-results-icon">📚</div>
        <h3>No curated books on "${escapeHtml(topic)}" yet</h3>
        <p>
          We don't have any vetted books on this topic in our database yet.
          Your request has been logged and we're working on adding more content.
        </p>
        <p class="no-results-cta">
          Please check back in 24-48 hours!
        </p>
      </div>
    `;
  }

  /**
   * Creates HTML for loading state.
   *
   * @returns {string} HTML string for loading message.
   */
  function createLoadingHtml() {
    return `
      <div class="no-results">
        <div class="no-results-icon">🔍</div>
        <h3>Searching...</h3>
        <p>Finding the best books for you...</p>
      </div>
    `;
  }

  /**
   * Creates HTML for error state.
   *
   * @param {string} message - Error message.
   * @returns {string} HTML string for error message.
   */
  function createErrorHtml(message) {
    return `
      <div class="no-results">
        <div class="no-results-icon">⚠️</div>
        <h3>Something went wrong</h3>
        <p>${escapeHtml(message)}</p>
      </div>
    `;
  }

  /**
   * Escapes HTML special characters to prevent XSS.
   *
   * @param {string} str - The string to escape.
   * @returns {string} The escaped string.
   */
  function escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  /**
   * Renders the search results to the page.
   *
   * @param {Array} books - Array of book objects to display.
   * @param {string} topic - The search topic for the description.
   * @param {string} audience - The audience description.
   */
  function renderResults(books, topic, audience) {
    // Show results section
    resultsSection.classList.remove('hidden');

    // Get heading element
    const resultsHeading = document.querySelector('.results-heading');

    // Remove any existing no-results element
    const existingNoResults = document.querySelector('.no-results-wrapper');
    if (existingNoResults) {
      existingNoResults.remove();
    }

    // Render book cards or no results message
    if (books.length > 0) {
      // Show heading and description for results
      if (resultsHeading) resultsHeading.style.display = '';
      resultsDescription.style.display = '';
      bookResultsContainer.style.display = '';

      let description = `Showing ${books.length} recommendation${books.length !== 1 ? 's' : ''} for "${topic}"`;
      if (audience) {
        description += ` for someone who ${audience}`;
      }
      resultsDescription.textContent = description;

      bookResultsContainer.innerHTML = books.map(createBookCard).join('');
    } else {
      // Hide heading, description, and grid for no results
      if (resultsHeading) resultsHeading.style.display = 'none';
      resultsDescription.style.display = 'none';
      bookResultsContainer.style.display = 'none';
      bookResultsContainer.innerHTML = '';

      // Insert no-results message before the grid
      const noResultsWrapper = document.createElement('div');
      noResultsWrapper.className = 'no-results-wrapper';
      noResultsWrapper.innerHTML = createNoResultsHtml(topic);
      bookResultsContainer.parentNode.insertBefore(noResultsWrapper, bookResultsContainer);
    }

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /**
   * Shows loading state.
   */
  function showLoading() {
    resultsSection.classList.remove('hidden');
    resultsDescription.textContent = '';
    bookResultsContainer.innerHTML = createLoadingHtml();
  }

  /**
   * Shows error state.
   *
   * @param {string} message - Error message.
   */
  function showError(message) {
    resultsSection.classList.remove('hidden');
    resultsDescription.textContent = '';
    bookResultsContainer.innerHTML = createErrorHtml(message);
  }

  /**
   * Handles the search action.
   */
  async function handleSearch() {
    const topic = topicInput.value.trim();
    const audience = audienceInput.value.trim();

    if (!topic) {
      topicInput.focus();
      topicInput.classList.add('error');
      setTimeout(() => topicInput.classList.remove('error'), 1000);
      return;
    }

    // Disable button during search
    searchButton.disabled = true;
    searchButton.textContent = 'Searching...';

    try {
      let results;

      if (useBackendApi) {
        // Show loading state for API calls
        showLoading();
        results = await searchBooksApi(topic, audience);
      } else {
        // Use local search (synchronous)
        results = searchBooksLocal(topic, audience);
      }

      renderResults(results, topic, audience);
    } catch (error) {
      console.error('Search error:', error);

      // Try falling back to local search
      if (useBackendApi && typeof BOOKS_DATABASE !== 'undefined') {
        console.log('Falling back to local search');
        useBackendApi = false;
        const results = searchBooksLocal(topic, audience);
        renderResults(results, topic, audience);
      } else {
        showError('Unable to search. Please try again later.');
      }
    } finally {
      // Re-enable button
      searchButton.disabled = false;
      searchButton.textContent = 'Find Books';
    }
  }

  /**
   * Initializes event listeners.
   */
  function initEventListeners() {
    // Search button click
    searchButton.addEventListener('click', handleSearch);

    // Enter key in inputs
    topicInput.addEventListener('keypress', function(event) {
      if (event.key === 'Enter') {
        if (audienceInput.value.trim()) {
          handleSearch();
        } else {
          audienceInput.focus();
        }
      }
    });

    audienceInput.addEventListener('keypress', function(event) {
      if (event.key === 'Enter') {
        handleSearch();
      }
    });

    // Remove error state on input
    topicInput.addEventListener('input', function() {
      this.classList.remove('error');
    });
  }

  /**
   * Initializes the application.
   */
  async function init() {
    initEventListeners();

    // Check if backend API is available
    useBackendApi = await checkApiAvailability();

    if (useBackendApi) {
      console.log('Using backend API');
    } else {
      console.log('Using local data fallback');
    }

    // Focus the topic input on page load
    topicInput.focus();
  }

  // Initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
