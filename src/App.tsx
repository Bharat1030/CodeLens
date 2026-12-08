
import { useEffect, useState } from 'react'
import './App.css'
import {
  getHealth,
  getRepositories,
  getDashboardStats,
  createRepository,
  searchCode,
  askCodeLens,
} from './api'

import type {
  Repository,
  DashboardStats,
  SearchResult,
  AskResponse,
} from './api'

function App() {
  const [activePage, setActivePage] = useState('Overview')
  const [repositories, setRepositories] = useState<Repository[]>([])
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [apiConnected, setApiConnected] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [showAddForm, setShowAddForm] = useState(false)
  const [repoName, setRepoName] = useState('')
  const [repoUrl, setRepoUrl] = useState('')
  const [repoDescription, setRepoDescription] = useState('')
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')
  const [successMessage, setSuccessMessage] = useState('')

  // Code Search state
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState<SearchResult[]>([])
  const [searchLoading, setSearchLoading] = useState(false)
  const [searchError, setSearchError] = useState('')
  const [hasSearched, setHasSearched] = useState(false)

  // Ask CodeLens state
  const [askQuery, setAskQuery] = useState('')
  const [askResponse, setAskResponse] = useState<AskResponse | null>(null)
  const [askLoading, setAskLoading] = useState(false)
  const [askError, setAskError] = useState('')
  const [hasAsked, setHasAsked] = useState(false)

  async function refreshDashboard() {
    const [health, repos, dashboardStats] = await Promise.all([
      getHealth(),
      getRepositories(),
      getDashboardStats(),
    ])

    setApiConnected(
      health.status === 'healthy' &&
      health.database === 'connected'
    )

    setRepositories(repos)
    setStats(dashboardStats)
  }

  useEffect(() => {
    async function loadDashboard() {
      try {
        await refreshDashboard()
        setError('')
      } catch (err) {
        setApiConnected(false)
        setError(
          err instanceof Error
            ? err.message
            : 'Unable to connect to API'
        )
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
  }, [])

  async function handleAddRepository(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()
    setFormError('')
    setSuccessMessage('')

    if (!repoName.trim()) {
      setFormError('Repository name is required.')
      return
    }

    try {
      const url = new URL(repoUrl.trim())

      if (!['http:', 'https:'].includes(url.protocol)) {
        throw new Error()
      }
    } catch {
      setFormError('Please enter a valid repository URL.')
      return
    }

    setSaving(true)

    try {
      await createRepository({
        name: repoName.trim(),
        repo_url: repoUrl.trim(),
        description: repoDescription.trim() || undefined,
      })

      await refreshDashboard()

      setRepoName('')
      setRepoUrl('')
      setRepoDescription('')
      setShowAddForm(false)
      setSuccessMessage('Repository added successfully.')
      setActivePage('Repositories')
    } catch (err) {
      setFormError(
        err instanceof Error
          ? err.message
          : 'Unable to add repository.'
      )
    } finally {
      setSaving(false)
    }
  }

  async function handleCodeSearch(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()

    if (!searchQuery.trim()) {
      setSearchError('Please enter something to search.')
      return
    }

    setSearchLoading(true)
    setSearchError('')
    setSearchResults([])
    setHasSearched(false)

    try {
      const response = await searchCode(searchQuery.trim(), 5)
      setSearchResults(response.results)
      setHasSearched(true)
    } catch (err) {
      setSearchError(
        err instanceof Error
          ? err.message
          : 'Unable to search code.'
      )
    } finally {
      setSearchLoading(false)
    }
  }

  // Ask questions using the RAG API
  async function handleAskCodeLens(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()

    if (!askQuery.trim()) {
      setAskError('Please enter a question.')
      return
    }

    setAskLoading(true)
    setAskError('')
    setAskResponse(null)
    setHasAsked(false)

    try {
      const response = await askCodeLens(askQuery.trim(), 5)
      setAskResponse(response)
      setHasAsked(true)
    } catch (err) {
      setAskError(
        err instanceof Error
          ? err.message
          : 'Unable to generate an answer.'
      )
    } finally {
      setAskLoading(false)
    }
  }

  const suggestedQuestions = [
    'Explain hybrid search in CodeLens',
    'How are code embeddings generated?',
    'Explain the RAG pipeline',
    'How does the database connection work?',
  ]

  const menuItems = [
    { name: 'Overview', icon: '◉' },
    { name: 'Repositories', icon: '▤' },
    { name: 'Code Search', icon: '⌕' },
    { name: 'Ask CodeLens', icon: '✧' },
  ]

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">{'{ }'}</div>
          <div>
            <h2>CodeLens</h2>
            <span>CODE INTELLIGENCE</span>
          </div>
        </div>

        <div className="workspace">
          <span className="workspace-dot"></span>
          Personal Workspace
          <span className="chevron">⌄</span>
        </div>

        <p className="menu-label">WORKSPACE</p>

        <nav>
          {menuItems.map((item) => (
            <button
              key={item.name}
              className={`nav-item ${
                activePage === item.name ? 'active' : ''
              }`}
              onClick={() => {
                setActivePage(item.name)
                setSuccessMessage('')
              }}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.name}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="status-card">
            <span className="status-indicator"></span>
            <div>
              <strong>System status</strong>
              <p>
                {apiConnected
                  ? 'Connected and ready'
                  : 'Disconnected'}
              </p>
            </div>
          </div>

          <div className="profile">
            <div className="avatar">U</div>
            <div>
              <strong>Developer</strong>
              <p>Personal account</p>
            </div>
            <span className="chevron">•••</span>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> <strong>{activePage}</strong>
          </div>

          <div className="topbar-right">
            <span className="api-status">
              <span className="status-indicator"></span>
              {apiConnected
                ? 'API Connected'
                : 'API Disconnected'}
            </span>
            <button className="icon-button">?</button>
          </div>
        </header>

        <div className="page-container">

          {/* OVERVIEW PAGE */}
          {activePage === 'Overview' ? (
            <>
              <section className="welcome-section">
                <div>
                  <p className="eyebrow">YOUR CODEBASE, UNDERSTOOD</p>
                  <h1>Good to see you again.</h1>
                  <p className="welcome-description">
                    Understand your codebase with AI-powered search
                    and intelligence.
                  </p>
                </div>
                <div className="date-label">CODELENS WORKSPACE</div>
              </section>

              {error && (
                <p className="welcome-description">API Error: {error}</p>
              )}

              <section className="stats-grid">
                <div className="stat-card">
                  <div className="stat-heading">
                    <span>Repositories</span>
                    <span className="stat-icon purple">▤</span>
                  </div>
                  <h2>
                    {loading ? '...' : stats?.total_repositories ?? 0}
                  </h2>
                  <p>Registered repositories</p>
                </div>

                <div className="stat-card">
                  <div className="stat-heading">
                    <span>Files Indexed</span>
                    <span className="stat-icon blue">⌘</span>
                  </div>
                  <h2>
                    {loading ? '...' : stats?.total_files ?? 0}
                  </h2>
                  <p>Source files analyzed</p>
                </div>

                <div className="stat-card">
                  <div className="stat-heading">
                    <span>Code Chunks</span>
                    <span className="stat-icon green">▦</span>
                  </div>
                  <h2>
                    {loading ? '...' : stats?.total_chunks ?? 0}
                  </h2>
                  <p>Searchable code segments</p>
                </div>

                <div className="stat-card">
                  <div className="stat-heading">
                    <span>Embeddings</span>
                    <span className="stat-icon orange">✧</span>
                  </div>
                  <h2>
                    {loading ? '...' : stats?.total_embeddings ?? 0}
                  </h2>
                  <p>Vector representations</p>
                </div>
              </section>

              <section className="content-grid">
                <div className="panel repository-panel">
                  <div className="panel-header">
                    <div>
                      <h3>Repositories</h3>
                      <p>Your indexed codebases</p>
                    </div>
                    <button
                      className="primary-button"
                      onClick={() => setActivePage('Repositories')}
                    >
                      + Add repository
                    </button>
                  </div>

                  {loading ? (
                    <p className="empty-repo">Loading repositories...</p>
                  ) : repositories.length === 0 ? (
                    <p className="empty-repo">No repositories found.</p>
                  ) : (
                    repositories.map((repo) => (
                      <div className="repository-item" key={repo.id}>
                        <div className="repo-icon">⌘</div>
                        <div className="repo-details">
                          <strong>{repo.name}</strong>
                          <p>{repo.repo_url}</p>
                          <div className="repo-tags">
                            <span>Repository #{repo.id}</span>
                            <span>
                              {repo.description || 'No description'}
                            </span>
                          </div>
                        </div>
                        <span className="repo-status">✓ Registered</span>
                      </div>
                    ))
                  )}
                </div>

                <div className="panel quick-panel">
                  <div className="panel-header">
                    <div>
                      <h3>Quick actions</h3>
                      <p>Explore your codebase</p>
                    </div>
                  </div>

                  <button
                    className="action-item"
                    onClick={() => setActivePage('Code Search')}
                  >
                    <span className="action-icon search-icon">⌕</span>
                    <span>
                      <strong>Search code</strong>
                      <small>Find functions, files and logic</small>
                    </span>
                    <span className="action-arrow">→</span>
                  </button>

                  <button
                    className="action-item"
                    onClick={() => setActivePage('Ask CodeLens')}
                  >
                    <span className="action-icon ai-icon">✧</span>
                    <span>
                      <strong>Ask CodeLens</strong>
                      <small>Ask questions about your project</small>
                    </span>
                    <span className="action-arrow">→</span>
                  </button>

                  <button
                    className="action-item"
                    onClick={() => setActivePage('Repositories')}
                  >
                    <span className="action-icon repo-action-icon">▤</span>
                    <span>
                      <strong>Manage repositories</strong>
                      <small>View and index codebases</small>
                    </span>
                    <span className="action-arrow">→</span>
                  </button>
                </div>
              </section>

              <section className="bottom-banner">
                <div className="banner-icon">✧</div>
                <div>
                  <h3>Your codebase has a lot to tell.</h3>
                  <p>
                    Use AI-powered hybrid search to discover the
                    connections hidden in your code.
                  </p>
                </div>
                <button onClick={() => setActivePage('Ask CodeLens')}>
                  Explore with AI →
                </button>
              </section>
            </>

          ) : activePage === 'Repositories' ? (

            /* REPOSITORIES PAGE */
            <>
              <section className="welcome-section">
                <div>
                  <p className="eyebrow">CODEBASE MANAGEMENT</p>
                  <h1>Your Repositories</h1>
                  <p className="welcome-description">
                    Manage and register your codebases in CodeLens.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => {
                    setFormError('')
                    setShowAddForm(true)
                  }}
                >
                  + Add Repository
                </button>
              </section>

              {successMessage && (
                <p className="success-message">{successMessage}</p>
              )}

              {showAddForm && (
                <section className="panel add-repo-panel">
                  <div className="panel-header">
                    <div>
                      <h3>Add New Repository</h3>
                      <p>Register a GitHub repository</p>
                    </div>
                    <button
                      className="close-button"
                      onClick={() => setShowAddForm(false)}
                    >
                      ✕
                    </button>
                  </div>

                  <form onSubmit={handleAddRepository}>
                    <label htmlFor="repoName">Repository Name</label>
                    <input
                      id="repoName"
                      type="text"
                      placeholder="e.g. My Project"
                      value={repoName}
                      onChange={(e) => setRepoName(e.target.value)}
                      maxLength={255}
                      required
                    />

                    <label htmlFor="repoUrl">
                      GitHub Repository URL
                    </label>
                    <input
                      id="repoUrl"
                      type="url"
                      placeholder="https://github.com/username/repository"
                      value={repoUrl}
                      onChange={(e) => setRepoUrl(e.target.value)}
                      required
                    />

                    <label htmlFor="repoDescription">
                      Description (Optional)
                    </label>
                    <textarea
                      id="repoDescription"
                      placeholder="Briefly describe your project..."
                      value={repoDescription}
                      onChange={(e) => setRepoDescription(e.target.value)}
                      rows={3}
                    />

                    {formError && (
                      <p className="form-error">{formError}</p>
                    )}

                    <div className="form-actions">
                      <button
                        type="button"
                        className="secondary-button"
                        onClick={() => setShowAddForm(false)}
                      >
                        Cancel
                      </button>

                      <button
                        type="submit"
                        className="primary-button"
                        disabled={saving}
                      >
                        {saving ? 'Adding...' : 'Add Repository'}
                      </button>
                    </div>
                  </form>
                </section>
              )}

              <section className="panel repository-page-panel">
                <div className="panel-header">
                  <div>
                    <h3>All Repositories</h3>
                    <p>
                      {repositories.length} registered repositories
                    </p>
                  </div>
                </div>

                {loading ? (
                  <p className="empty-repo">Loading repositories...</p>
                ) : repositories.length === 0 ? (
                  <p className="empty-repo">
                    No repositories registered yet.
                  </p>
                ) : (
                  repositories.map((repo) => (
                    <div className="repository-item" key={repo.id}>
                      <div className="repo-icon">⌘</div>
                      <div className="repo-details">
                        <strong>{repo.name}</strong>
                        <p>{repo.repo_url}</p>
                        <div className="repo-tags">
                          <span>Repository #{repo.id}</span>
                          <span>
                            {repo.description || 'No description'}
                          </span>
                        </div>
                      </div>
                      <span className="repo-status">✓ Registered</span>
                    </div>
                  ))
                )}
              </section>
            </>

          ) : activePage === 'Code Search' ? (

            /* CODE SEARCH PAGE */
            <>
              <section className="welcome-section">
                <div>
                  <p className="eyebrow">INTELLIGENT CODE DISCOVERY</p>
                  <h1>Search Your Codebase</h1>
                  <p className="welcome-description">
                    Find functions, files and code snippets using
                    vector and keyword search.
                  </p>
                </div>
                <div className="date-label">HYBRID SEARCH · RRF</div>
              </section>

              <section className="panel code-search-panel">
                <div className="panel-header">
                  <div>
                    <h3>Code Search</h3>
                    <p>Search across your indexed code chunks</p>
                  </div>
                  <span className="search-mode-badge">Hybrid Search</span>
                </div>

                <form
                  className="code-search-form"
                  onSubmit={handleCodeSearch}
                >
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="e.g. database connection, hybrid search, embeddings..."
                    aria-label="Search code"
                  />

                  <button
                    type="submit"
                    className="primary-button"
                    disabled={searchLoading}
                  >
                    {searchLoading ? 'Searching...' : '⌕ Search'}
                  </button>
                </form>

                <p className="search-hint">
                  Search uses semantic similarity and keyword matching
                  combined with Reciprocal Rank Fusion.
                </p>

                {searchError && (
                  <p className="form-error">{searchError}</p>
                )}
              </section>

              {searchLoading && (
                <section className="panel search-state-panel">
                  <p className="empty-repo">
                    Searching your indexed code...
                  </p>
                </section>
              )}

              {hasSearched && !searchLoading && (
                <section className="search-results-section">
                  <div className="search-results-heading">
                    <div>
                      <h3>Search Results</h3>
                      <p>
                        {searchResults.length} matching code chunks
                        for "{searchQuery}"
                      </p>
                    </div>
                  </div>

                  {searchResults.length === 0 ? (
                    <div className="panel search-state-panel">
                      <p className="empty-repo">
                        No matching code found. Try another search term.
                      </p>
                    </div>
                  ) : (
                    searchResults.map((result, index) => (
                      <article
                        className="panel search-result-card"
                        key={result.chunk_id}
                      >
                        <div className="search-result-top">
                          <div className="search-result-file">
                            <span className="result-number">
                              {index + 1}
                            </span>
                            <div>
                              <strong>{result.file_path}</strong>
                              <p>
                                {result.language || 'Unknown language'}
                                {' · '}
                                Lines {result.start_line}–{result.end_line}
                              </p>
                            </div>
                          </div>

                          <span className="rrf-score">
                            RRF: {result.rrf_score.toFixed(6)}
                          </span>
                        </div>

                        <pre className="code-result-content">
                          <code>{result.content}</code>
                        </pre>

                        <div className="search-result-footer">
                          <span>Chunk #{result.chunk_id}</span>
                          <span>
                            Vector rank: {result.vector_rank ?? 'N/A'}
                          </span>
                          <span>
                            Keyword rank: {result.keyword_rank ?? 'N/A'}
                          </span>

                          {result.similarity !== undefined && (
                            <span>
                              Similarity: {result.similarity.toFixed(4)}
                            </span>
                          )}

                          {result.relevance !== undefined && (
                            <span>
                              Relevance: {result.relevance.toFixed(4)}
                            </span>
                          )}
                        </div>
                      </article>
                    ))
                  )}
                </section>
              )}

              {!hasSearched && !searchLoading && (
                <section className="panel search-state-panel">
                  <div className="search-empty-icon">⌕</div>
                  <h3>Ready to explore your code?</h3>
                  <p>
                    Enter a function name, programming concept or
                    keyword to find relevant code.
                  </p>
                </section>
              )}
            </>

          ) : activePage === 'Ask CodeLens' ? (

            /* ASK CODELENS PAGE */
            <>
              <section className="welcome-section">
                <div>
                  <p className="eyebrow">AI-POWERED CODE UNDERSTANDING</p>
                  <h1>Ask CodeLens</h1>
                  <p className="welcome-description">
                    Ask questions about your codebase and get answers
                    grounded in your indexed source code.
                  </p>
                </div>
                <div className="date-label">RAG · AI ASSISTANT</div>
              </section>

              <section className="panel ask-panel">
                <div className="panel-header">
                  <div>
                    <h3>Chat with your codebase</h3>
                    <p>
                      CodeLens retrieves relevant code and generates
                      an answer using your local AI model.
                    </p>
                  </div>
                  <span className="search-mode-badge">RAG Assistant</span>
                </div>

                {!hasAsked && (
                  <div className="suggested-questions">
                    <p>Try asking:</p>
                    <div className="suggestion-list">
                      {suggestedQuestions.map((question) => (
                        <button
                          type="button"
                          key={question}
                          className="suggestion-button"
                          onClick={() => setAskQuery(question)}
                        >
                          {question}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                <form
                  className="ask-form"
                  onSubmit={handleAskCodeLens}
                >
                  <textarea
                    value={askQuery}
                    onChange={(e) => setAskQuery(e.target.value)}
                    placeholder="Ask something about your codebase..."
                    aria-label="Ask CodeLens a question"
                    rows={3}
                    disabled={askLoading}
                  />

                  <div className="ask-form-footer">
                    <span>Answers are based on retrieved code context.</span>
                    <button
                      type="submit"
                      className="primary-button"
                      disabled={askLoading || !askQuery.trim()}
                    >
                      {askLoading ? 'Thinking...' : '✧ Ask CodeLens'}
                    </button>
                  </div>
                </form>

                {askError && (
                  <p className="form-error">{askError}</p>
                )}
              </section>

              {askLoading && (
                <section className="panel ask-loading-panel">
                  <div className="search-empty-icon">✧</div>
                  <h3>CodeLens is thinking...</h3>
                  <p>
                    Searching relevant code and generating your answer.
                  </p>
                </section>
              )}

              {hasAsked && askResponse && !askLoading && (
                <section className="ask-response-section">
                  <div className="ask-question-heading">
                    <span className="ask-avatar">U</span>
                    <div>
                      <p className="ask-label">YOUR QUESTION</p>
                      <strong>{askResponse.query}</strong>
                    </div>
                  </div>

                  <article className="panel answer-card">
                    <div className="answer-heading">
                      <span className="ai-answer-icon">✧</span>
                      <div>
                        <h3>CodeLens Answer</h3>
                        <p>Generated from your indexed codebase</p>
                      </div>
                    </div>

                    <div className="answer-content">
                      {askResponse.answer}
                    </div>
                  </article>

                  <section className="ask-sources-section">
                    <div className="search-results-heading">
                      <div>
                        <h3>Source References</h3>
                        <p>
                          {askResponse.sources.length} code chunks
                          used as context for this answer
                        </p>
                      </div>
                    </div>

                    {askResponse.sources.length === 0 ? (
                      <div className="panel search-state-panel">
                        <p className="empty-repo">
                          No source references were returned.
                        </p>
                      </div>
                    ) : (
                      askResponse.sources.map((source, index) => (
                        <article
                          className="panel ask-source-card"
                          key={`${source.chunk_id}-${index}`}
                        >
                          <div className="search-result-top">
                            <div className="search-result-file">
                              <span className="result-number">
                                {index + 1}
                              </span>
                              <div>
                                <strong>{source.file_path}</strong>
                                <p>
                                  {source.language || 'Unknown language'}
                                  {' · '}
                                  Lines {source.start_line}–{source.end_line}
                                </p>
                              </div>
                            </div>

                            <span className="rrf-score">
                              RRF: {source.rrf_score.toFixed(6)}
                            </span>
                          </div>

                          <div className="search-result-footer">
                            <span>Chunk #{source.chunk_id}</span>
                            <span>Retrieved source</span>
                          </div>
                        </article>
                      ))
                    )}
                  </section>
                </section>
              )}

              {!hasAsked && !askLoading && (
                <section className="panel search-state-panel ask-empty-panel">
                  <div className="search-empty-icon">✧</div>
                  <h3>Your codebase, ready to answer.</h3>
                  <p>
                    Ask how a function works, how components connect,
                    or how a feature is implemented.
                  </p>
                </section>
              )}
            </>
          ) : null}

          <footer>
            <span>CodeLens v1.0.0</span>
            <span>
              Built for developers, powered by intelligence.
            </span>
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App
