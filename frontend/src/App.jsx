
import { useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8000/api/v1'

function App() {
  const [activeTab, setActiveTab] = useState('overview')
  const [message, setMessage] = useState('')
  const [source, setSource] = useState('whatsapp')
  const [url, setUrl] = useState('')
  const [claim, setClaim] = useState('')
  const [articleTitles, setArticleTitles] = useState('')
  const [topK, setTopK] = useState(5)

  const [messageResult, setMessageResult] = useState(null)
  const [urlResult, setUrlResult] = useState(null)
  const [claimResult, setClaimResult] = useState(null)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function callApi(endpoint, payload) {
    const response = await fetch(`${API}/${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })

    const data = await response.json().catch(() => ({}))

    if (!response.ok) {
      throw new Error(
        data.detail || `Request failed (${response.status})`
      )
    }

    return data
  }

  async function runAnalysis(e, endpoint, payload, setter) {
    e.preventDefault()
    setLoading(true)
    setError('')
    setter(null)

    try {
      const result = await callApi(endpoint, payload)
      setter(result)
    } catch (err) {
      setError(err.message || 'Analysis failed. Check the backend.')
    } finally {
      setLoading(false)
    }
  }

  const navigation = [
    { id: 'overview', icon: '◉', label: 'Overview' },
    { id: 'message', icon: '✉', label: 'Message Scanner' },
    { id: 'url', icon: '↗', label: 'URL Scanner' },
    { id: 'claim', icon: '✓', label: 'Claim Verification' }
  ]

  const pageTitle =
    navigation.find(item => item.id === activeTab)?.label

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
            API configured
          </div>
          <small>TRUSTLENS AI · Prototype v1.0</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">Workspace / {activeTab}</div>
            <h3>{pageTitle}</h3>
          </div>
          <div className="user-avatar">TL</div>
        </header>

        {error && <div className="error-banner">⚠ {error}</div>}

        {activeTab === 'overview' && (
          <section className="page">
            <div className="welcome">
              <div>
                <span className="eyebrow">
                  DIGITAL SAFETY INTELLIGENCE
                </span>
                <h1>See the Evidence.<br />Understand the Risk.</h1>
                <p>
                  Analyse suspicious messages, URLs and factual claims
                  through machine learning, risk indicators and retrieved
                  evidence.
                </p>
              </div>
              <div className="hero-symbol">⌕</div>
            </div>

            <div className="section-heading">
              <h2>Analysis modules</h2>
              <p>Choose what you want to examine.</p>
            </div>

            <div className="module-grid">
              <ModuleCard
                color="purple"
                icon="✉"
                title="Message Analysis"
                description="Inspect messages for spam, impersonation, urgency, OTP and payment-related indicators."
                onClick={() => setActiveTab('message')}
              />

              <ModuleCard
                color="blue"
                icon="↗"
                title="URL Risk Analysis"
                description="Examine URLs using a phishing classifier, heuristic indicators and SHAP explanations."
                onClick={() => setActiveTab('url')}
              />

              <ModuleCard
                color="green"
                icon="✓"
                title="Claim Verification"
                description="Assess factual claims using retrieved passages and evidence-grounded verification."
                onClick={() => setActiveTab('claim')}
              />
            </div>

            <div className="notice">
              <strong>Research prototype</strong>
              <p>
                TRUSTLENS AI provides preliminary assessments. Model
                predictions, heuristic indicators and retrieved evidence
                are not guarantees of safety or factual correctness.
              </p>
            </div>
          </section>
        )}

        {activeTab === 'message' && (
          <section className="page">
            <span className="eyebrow">MESSAGE INTELLIGENCE</span>
            <h1 className="page-title">Message Scanner</h1>
            <p className="page-description">
              Identify possible spam, impersonation and fraud indicators.
            </p>

            <form
              className="scanner-card"
              onSubmit={e => runAnalysis(
                e,
                'messages/analyze',
                { message, source },
                setMessageResult
              )}
            >
              <label>Message source</label>
              <select
                value={source}
                onChange={e => setSource(e.target.value)}
              >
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
                placeholder="Paste the message you want to analyse..."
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
              <MessageResults result={messageResult} />
            )}
          </section>
        )}

        {activeTab === 'url' && (
          <section className="page">
            <span className="eyebrow">URL INTELLIGENCE</span>
            <h1 className="page-title">URL Risk Scanner</h1>
            <p className="page-description">
              Evaluate phishing probability and inspect model explanations.
            </p>

            <form
              className="scanner-card"
              onSubmit={e => runAnalysis(
                e,
                'urls/analyze',
                { url },
                setUrlResult
              )}
            >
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

            {urlResult && <URLResults result={urlResult} />}
          </section>
        )}

        {activeTab === 'claim' && (
          <section className="page">
            <span className="eyebrow">EVIDENCE INTELLIGENCE</span>
            <h1 className="page-title">Claim Verification</h1>
            <p className="page-description">
              Examine a factual claim against retrieved Wikipedia evidence.
            </p>

            <form
              className="scanner-card"
              onSubmit={e => {
                const titles = articleTitles
                  .split(',')
                  .map(title => title.trim())
                  .filter(Boolean)

                runAnalysis(
                  e,
                  'claims/verify',
                  { claim, article_titles: titles, top_k: Number(topK) },
                  setClaimResult
                )
              }}
            >
              <label>Factual claim</label>
              <textarea
                value={claim}
                onChange={e => setClaim(e.target.value)}
                placeholder="Example: Alexandra Daddario is an actress."
                minLength={5}
                maxLength={2000}
                required
              />

              <label>Wikipedia article titles</label>
              <input
                type="text"
                value={articleTitles}
                onChange={e => setArticleTitles(e.target.value)}
                placeholder="Example: Alexandra Daddario"
                required
              />
              <small className="field-help">
                Separate multiple article titles using commas.
                Use relevant article titles for evidence retrieval.
              </small>

              <label>Maximum evidence passages</label>
              <select
                value={topK}
                onChange={e => setTopK(Number(e.target.value))}
              >
                {[3, 5, 7, 10].map(value => (
                  <option key={value} value={value}>{value}</option>
                ))}
              </select>

              <div className="input-footer">
                <span>Evidence-based assessment</span>
                <button className="primary-button" disabled={loading}>
                  {loading ? 'Verifying...' : 'Verify claim →'}
                </button>
              </div>
            </form>

            {claimResult && <ClaimResults result={claimResult} />}
          </section>
        )}
      </main>
    </div>
  )
}

function ModuleCard({ color, icon, title, description, onClick }) {
  return (
    <button className="module-card" onClick={onClick}>
      <div className={`module-icon ${color}`}>{icon}</div>
      <h3>{title}</h3>
      <p>{description}</p>
      <span className="module-link">Open module →</span>
    </button>
  )
}

function Metric({ label, value }) {
  return (
    <div>
      <strong>{value ?? 'N/A'}</strong>
      <span>{label}</span>
    </div>
  )
}

function MessageResults({ result }) {
  const fraud = result.fraud_analysis || {}
  const spam = result.spam_analysis || {}
  const indicators = fraud.indicators || []

  return (
    <section className="result-card">
      <ResultHeading
        title="Message assessment"
        verdict={result.verdict}
      />

      <div className="result-summary">
        <Metric label="Risk score" value={`${result.risk_score}%`} />
        <Metric label="Confidence" value={`${result.confidence}%`} />
        <Metric label="Uncertainty" value={`${result.uncertainty}%`} />
      </div>

      <h3>Assessment explanation</h3>
      <p className="empty-result">{result.explanation}</p>

      <h3>Spam model assessment</h3>
      <div className="result-summary">
        <Metric label="Prediction" value={spam.prediction} />
        <Metric label="Model" value={spam.model} />
      </div>
      <p className="empty-result">{spam.message}</p>

      <h3>Fraud indicators</h3>
      {indicators.length ? (
        indicators.map((item, index) => (
          <Indicator key={index} item={item} />
        ))
      ) : (
        <p className="empty-result">No fraud indicators detected.</p>
      )}

      <p className="result-disclaimer">{result.distinction_note}</p>
    </section>
  )
}

function URLResults({ result }) {
  const ml = result.ml_assessment || {}
  const heuristic = result.heuristic_assessment || {}
  const explanation = ml.explanation || {}

  return (
    <section className="result-card">
      <ResultHeading
        title="URL risk assessment"
        verdict={ml.prediction || 'Assessment unavailable'}
      />

      <p className="empty-result">
        <strong>URL:</strong> {result.url_details?.original_url}
        <br />
        <strong>Hostname:</strong> {result.url_details?.hostname}
      </p>

      <div className="result-summary">
        <Metric
          label="Phishing probability"
          value={`${((ml.phishing_probability ?? 0) * 100).toFixed(2)}%`}
        />
        <Metric
          label="Legitimate probability"
          value={`${((ml.legitimate_probability ?? 0) * 100).toFixed(2)}%`}
        />
      </div>

      <h3>Heuristic indicators</h3>
      {(heuristic.indicators || []).length ? (
        heuristic.indicators.map((item, index) => (
          <Indicator key={index} item={item} />
        ))
      ) : (
        <p className="empty-result">No heuristic indicators detected.</p>
      )}

      <h3>SHAP explanation</h3>
      {explanation.status === 'success' ? (
        <>
          <p className="field-help">
            Positive SHAP values push the model towards phishing.
            Negative values push it towards legitimate.
          </p>
          <FactorList
            title="Factors pushing towards phishing"
            factors={explanation.top_phishing_factors}
          />
          <FactorList
            title="Factors pushing towards legitimate"
            factors={explanation.top_legitimate_factors}
          />
        </>
      ) : (
        <p className="empty-result">
          {explanation.message || 'SHAP explanation unavailable.'}
        </p>
      )}

      <p className="result-disclaimer">
        Model probabilities are estimates, not guarantees that a website
        is safe or malicious.
      </p>
    </section>
  )
}

function ClaimResults({ result }) {
  const verdict = result.verdict || 'UNKNOWN'
  const used = result.evidence_used || []
  const evidence = result.evidence_details || []

  return (
    <section className="result-card">
      <ResultHeading title="Claim assessment" verdict={verdict} />

      <p className="empty-result">
        <strong>Claim:</strong> {result.claim}
      </p>

      <h3>Explanation</h3>
      <p className="empty-result">{result.explanation}</p>

      <h3>Evidence used by verifier</h3>
      <p className="field-help">
        Referenced passage numbers: {used.length ? used.join(', ') : 'None'}
      </p>

      {evidence.length ? evidence.map((item, index) => (
        <div className="evidence-item" key={`${item.passage_number}-${index}`}>
          <div className="evidence-meta">
            Passage {item.passage_number}
            {item.article ? ` · ${item.article}` : ''}
            {item.paragraph_index != null
              ? ` · Paragraph ${item.paragraph_index}`
              : ''}
            {used.includes(item.passage_number) ? ' · Cited by verifier' : ''}
          </div>
          <p>{item.text}</p>
        </div>
      )) : (
        <p className="empty-result">No evidence passages were returned.</p>
      )}

      <p className="result-disclaimer">
        Retrieved evidence and model verdicts may be incomplete or incorrect.
        Review the cited passages before relying on the assessment.
      </p>
    </section>
  )
}

function ResultHeading({ title, verdict }) {
  const normalized = String(verdict).toLowerCase()
  const warning = [
    'phishing',
    'refutes',
    'likely fraudulent or false',
    'suspicious'
  ].some(term => normalized.includes(term))

  return (
    <div className="result-header">
      <div>
        <span className="eyebrow">ANALYSIS COMPLETE</span>
        <h2>{title}</h2>
      </div>
      <span className={`risk-badge ${warning ? 'warning' : 'neutral'}`}>
        {verdict}
      </span>
    </div>
  )
}

function Indicator({ item }) {
  return (
    <div className="indicator">
      <span className="indicator-icon">!</span>
      <div>
        <strong>
          {String(item.type || 'Indicator').replaceAll('_', ' ')}
          {item.severity ? ` · ${item.severity}` : ''}
        </strong>
        <p>{item.reason}</p>
        {item.matched_keywords?.length > 0 && (
          <small>Matched: {item.matched_keywords.join(', ')}</small>
        )}
      </div>
    </div>
  )
}

function FactorList({ title, factors = [] }) {
  return (
    <>
      <h3>{title}</h3>
      {factors.length ? factors.map((factor, index) => (
        <div className="evidence-item" key={`${factor.feature}-${index}`}>
          <strong>{String(factor.feature).replaceAll('_', ' ')}</strong>
          <p>
            Feature value: {Number(factor.feature_value).toFixed(4)}
            {' · '}
            SHAP value: {Number(factor.shap_value).toFixed(5)}
          </p>
        </div>
      )) : (
        <p className="empty-result">No factors available.</p>
      )}
    </>
  )
}

export default App
