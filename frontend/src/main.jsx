import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const Words = ({ title, items, kind }) => (
  <section><h2>{title}</h2>
    {items.length ? <ul>{items.map(w => <li key={w} className={kind}>{w}</li>)}</ul> : <p>None found.</p>}
  </section>)

function App() {
  const [file, setFile] = useState(null)
  const [job, setJob] = useState('')
  const [state, setState] = useState({})

  async function check(e) {
    e.preventDefault()
    setState({ busy: true })
    const body = new FormData()
    body.append('resume', file); body.append('job', job)
    try {
      const res = await fetch(`${API}/analyse`, { method: 'POST', body })
      const data = await res.json()
      if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Check the file and job description.')
      setState({ result: data })
    } catch (err) {
      setState({ error: err instanceof TypeError ? "Couldn't reach the server. Try again in a minute." : err.message })
    }
  }

  const r = state.result
  return (
    <main>
      <h1>Resume Screener</h1>
      <p>See which skills in a job description your CV mentions. Your file isn’t saved.</p>
      <form onSubmit={check}>
        <label>Your CV (PDF or DOCX, up to 2 MB)
          <input type="file" accept=".pdf,.docx" required onChange={e => setFile(e.target.files[0])} /></label>
        <label>Job description
          <textarea rows="9" minLength="50" maxLength="20000" required value={job} onChange={e => setJob(e.target.value)} /></label>
        <button disabled={state.busy}>{state.busy ? 'Checking…' : 'Check match'}</button>
        {state.busy && <p role="status">The free server can take about a minute to wake up.</p>}
        {state.error && <p role="alert">{state.error}</p>}
      </form>
      {r && <div aria-live="polite">
        <p className="score">{r.score === null ? 'Not enough to score' : `${r.score}% match`}</p>
        <p>{r.score === null ? 'Fewer than 3 known skills were found in the job description. Paste the full requirements section.'
          : `70% skill coverage (${r.coverage}%) and 30% text similarity (${r.similarity}%).`}</p>
        <Words title="Skills you mention" items={r.matched} kind="hit" />
        <Words title="Skills not found in your CV" items={r.missing} kind="gap" />
        <Words title="Shared keywords" items={r.keywords} />
      </div>}
    </main>)
}
createRoot(document.getElementById('root')).render(<App />)
