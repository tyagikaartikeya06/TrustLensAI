
import { useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8000/api/v1'

function App() {
  const [activeTab, setActiveTab] = useState('overview')
  const [message, setMessage] = useState('')
  const [source, setSource] = useState('whatsapp')
  const [url, setUrl] = useState('')
  const [messageResult, setMessageResult] = useState(null)
  const [urlResult, setUrlResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function scanMessage(e) {
    e.preventDefault()
    setLoading(true)
    setError('')
    setMessageResult(null)

    try {
      const response = await fetch(`${API}/messages/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, source })
      })

      if (!response.ok) throw new Error('Message analysis failed.')
      setMessageResult(await response.json())
    } catch (err) {
      setError(err.message + ' Check whether the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  async function scanUrl(e) {
    e.preventDefault()
    setLoading(true)
    setError('')
    setUrlResult(null)

    try {
      const response = await fetch(`${API}/urls/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      })

      if (!response.ok) throw new Error('URL analysis failed.')
      setUrlResult(await response.json())
    } catch (err) {
      setError(err.message + ' Check whether the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  const navigation = [
    { id: 'overview', icon: '◫', label: 'Overview' },
    { id: 'message', icon: '✉', label: 'Message Scanner' },
    { id: 'url', icon: '↗', label: 'URL Scanner' }
  ]

  const result = activeTab === 'message' ? messageResult : urlResult

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">T</div>
          <div>
            <h2>TRUSTLENS<span> AI</span></h2>
            <small>DIGITAL TRUST PLATFORM</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {navigation.map(item => (
            <button
              key={item.id}
              className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
              onClick={() => {
                setActiveTab(item.id)
                setError('')
              }}
            >
              <span>{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot"></span>
            API integration configured
          </div>
          <small>TRUSTLENS AI · Prototype v1.0</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">Workspace / {activeTab}</div>
            <h3>
              {navigation.find(item => item.id === activeTab)?.label}
            </h3>
          </div>
          <div className="topbar-right">
            <span className="user-avatar">TL</span>
          </div>
        </header>

        {error && <div className="error-banner">⚠ {error}</div>}

        {activeTab === 'overview' && (
          <section className="page">
            <div className="welcome">
              <div>
                <span className="eyebrow">DIGITAL SAFETY INTELLIGENCE</span>
                <h1>See the Evidence.<br />Understand the Risk.</h1>
                <p>
                  Analyse suspicious messages and URLs with transparent,
                  evidence-based risk indicators.
                </p>
              </div>
              <div className="hero-symbol">⌁</div>
            </div>

            <div className="section-heading">
              <div>
                <h2>Analysis modules</h2>
                <p>Choose what you want to examine.</p>
              </div>
            </div>

            <div className="module-grid">
              <button className="module-card" onClick={() => setActiveTab('message')}>
                <div className="module-icon purple">✉</div>
                <h3>Message Analysis</h3>
                <p>Inspect suspicious messages for urgency, OTP requests,
                  prize scams and payment-related indicators.</p>
                <span className="module-link">Open scanner →</span>
              </button>

              <button className="module-card" onClick={() => setActiveTab('url')}>
                <div className="module-icon blue">↗</div>
                <h3>URL Risk Analysis</h3>
                <p>Examine URLs for insecure protocols, sensitive keywords,
                  IP-based hosts and shortened links.</p>
                <span className="module-link">Open scanner →</span>
              </button>

              <div className="module-card disabled-card">
                <div className="module-icon green">⌕</div>
                <h3>Claim Verification</h3>
                <p>Evidence-grounded factual claim verification.</p>
                <span className="coming-soon">Planned module</span>
              </div>
            </div>

            <div className="notice">
              <strong>Research prototype</strong>
              <p>
                Current message and URL analysis uses rule-based indicators.
                Results are preliminary and do not establish that a message
                or website is fraudulent or safe.
              </p>
            </div>
          </section>
        )}

        {activeTab === 'message' && (
          <section className="page">
            <span className="eyebrow">MESSAGE INTELLIGENCE</span>
            <h1 className="page-title">Message Scanner</h1>
            <p className="page-description">
              Submit a suspicious message to identify potential risk indicators.
            </p>

            <form className="scanner-card" onSubmit={scanMessage}>
              <label>Message source</label>
              <select value={source} onChange={e => setSource(e.target.value)}>
                <option value="whatsapp">WhatsApp</option>
                <option value="instagram">Instagram</option>
                <option value="facebook">Facebook</option>
                <option value="sms">SMS</option>
                <option value="email">Email</option>
                <option value="other">Other</option>
              </select>

              <label>Suspicious message</label>
              <textarea
                value={message}
                onChange={e => setMessage(e.target.value)}
                placeholder="Paste the message you want TRUSTLENS AI to analyse..."
                minLength={3}
                maxLength={5000}
                required
              />

              <div className="input-footer">
                <span>{message.length}/5000 characters</span>
                <button className="primary-button" disabled={loading}>
                  {loading ? 'Analysing...' : 'Analyse message →'}
                </button>
              </div>
            </form>

            {messageResult && (
              <ResultPanel result={messageResult} />
            )}
          </section>
        )}

        {activeTab === 'url' && (
          <section className="page">
            <span className="eyebrow">URL INTELLIGENCE</span>
            <h1 className="page-title">URL Risk Scanner</h1>
            <p className="page-description">
              Examine a URL for potentially suspicious characteristics.
            </p>

            <form className="scanner-card" onSubmit={scanUrl}>
              <label>Website URL</label>
              <input
                type="text"
                value={url}
                onChange={e => setUrl(e.target.value)}
                placeholder="https://example.com/login"
                minLength={5}
                maxLength={2048}
                required
              />

              <div className="input-footer">
                <span>Enter the complete URL</span>
                <button className="primary-button" disabled={loading}>
                  {loading ? 'Analysing...' : 'Analyse URL →'}
                </button>
              </div>
            </form>

            {urlResult && (
              <ResultPanel result={urlResult} />
            )}
          </section>
        )}
      </main>
    </div>
  )
}

function ResultPanel({ result }) {
  const analysis = result.analysis
  const indicators = analysis.indicators || []

  return (
    <section className="result-card">
      <div className="result-header">
        <div>
          <span className="eyebrow">ANALYSIS COMPLETE</span>
          <h2>Analysis results</h2>
        </div>
        <span className={`risk-badge ${indicators.length ? 'warning' : 'neutral'}`}>
          {result.risk_level.replaceAll('_', ' ')}
        </span>
      </div>

      <div className="result-summary">
        <div>
          <strong>{indicators.length}</strong>
          <span>Indicators detected</span>
        </div>
        <div>
          <strong>{result.module === 'message_analysis' ? 'Message' : 'URL'}</strong>
          <span>Analysis type</span>
        </div>
      </div>

      <h3>Detected indicators</h3>

      {indicators.length === 0 ? (
        <p className="empty-result">
          No indicators from the current rule set were detected.
          This does not guarantee safety.
        </p>
      ) : (
        indicators.map((item, index) => (
          <div className="indicator" key={index}>
            <span className="indicator-icon">!</span>
            <div>
              <strong>{item.type.replaceAll('_', ' ')}</strong>
              <p>{item.reason}</p>
              {item.matched_keywords && (
                <small>Matched: {item.matched_keywords.join(', ')}</small>
              )}
            </div>
          </div>
        ))
      )}

      <p className="result-disclaimer">
        These are preliminary rule-based indicators, not proof of fraud.
      </p>
    </section>
  )
}

export default App
