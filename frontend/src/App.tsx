import React, { useMemo, useState } from 'react'

type StatusResp = {
  task_id: string
  state: string
  meta?: any
  result?: { job_id: string; result_file: string }
}

function secondsToHms(s: number) {
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const sec = Math.floor(s % 60)
  const pad = (n:number)=> String(n).padStart(2,'0')
  if (h>0) return `${h}:${pad(m)}:${pad(sec)}`
  return `${m}:${pad(sec)}`
}

export default function App() {
  const [file, setFile] = useState<File | null>(null)
  const [chunkSeconds, setChunkSeconds] = useState(60)
  const [taskId, setTaskId] = useState<string | null>(null)
  const [status, setStatus] = useState<StatusResp | null>(null)
  const [jobId, setJobId] = useState<string | null>(null)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)

  const canUpload = useMemo(() => !!file, [file])

  async function upload() {
    setError(null); setResult(null); setJobId(null); setTaskId(null); setStatus(null)
    if (!file) return
    const form = new FormData()
    form.append('file', file)
    form.append('chunk_seconds', String(chunkSeconds))

    const resp = await fetch('/api/upload', { method: 'POST', body: form })
    if (!resp.ok) {
      const t = await resp.text()
      setError(t)
      return
    }
    const data = await resp.json()
    setTaskId(data.task_id)
  }

  async function poll() {
    if (!taskId) return
    const resp = await fetch(`/api/status/${taskId}`)
    const data = await resp.json()
    setStatus(data)
    if (data.state === 'SUCCESS' && data.result?.job_id) {
      setJobId(data.result.job_id)
      const r = await fetch(`/api/result/${data.result.job_id}`)
      const payload = await r.json()
      setResult(payload)
    }
  }

  return (
    <div style={{ maxWidth: 980, margin: '40px auto', padding: 16, fontFamily: 'system-ui, Arial' }}>
      <h1>AI-Powered Lecture Video Summarizer</h1>
      <p style={{ color: '#444' }}>
        Upload a lecture video. The backend extracts audio, chunks it, transcribes, summarizes, and generates keywords + topic-wise summaries.
      </p>

      <div style={{ display:'flex', gap: 12, alignItems:'center', flexWrap:'wrap', padding: 12, border:'1px solid #ddd', borderRadius: 8 }}>
        <input type="file" accept="video/*" onChange={(e)=> setFile(e.target.files?.[0] ?? null)} />
        <label>
          Chunk seconds:&nbsp;
          <input type="number" min={15} max={300} value={chunkSeconds} onChange={(e)=> setChunkSeconds(parseInt(e.target.value || '60'))} />
        </label>
        <button disabled={!canUpload} onClick={upload}>Upload & Process</button>
        <button disabled={!taskId} onClick={poll}>Refresh Status</button>
      </div>

      {error && (
        <pre style={{ whiteSpace:'pre-wrap', background:'#fee', padding:12, borderRadius:8, border:'1px solid #fbb' }}>
          {error}
        </pre>
      )}

      {taskId && (
        <div style={{ marginTop: 16 }}>
          <div><b>Task:</b> {taskId}</div>
          <div><b>Status:</b> {status?.state ?? 'PENDING'}</div>
          {status?.meta?.stage && <div><b>Stage:</b> {status.meta.stage}</div>}
        </div>
      )}

      {result && (
        <div style={{ marginTop: 24 }}>
          <h2>Overall Summary</h2>
          <pre style={{ whiteSpace:'pre-wrap', background:'#f7f7f7', padding:12, borderRadius:8 }}>{result.overall_summary}</pre>

          <h2>Keywords</h2>
          <div style={{ display:'flex', gap:8, flexWrap:'wrap' }}>
            {result.keywords?.map((k:string)=> (
              <span key={k} style={{ padding:'6px 10px', border:'1px solid #ddd', borderRadius: 999 }}>{k}</span>
            ))}
          </div>

          <h2 style={{ marginTop: 20 }}>Topic-wise Summaries</h2>
          <div style={{ display:'grid', gap: 12 }}>
            {result.topic_summaries?.map((t:any, idx:number)=> (
              <div key={idx} style={{ border:'1px solid #ddd', borderRadius: 8, padding: 12 }}>
                <div style={{ fontSize: 14, color:'#555' }}>
                  {secondsToHms(t.start)} - {secondsToHms(t.end)}
                </div>
                <pre style={{ whiteSpace:'pre-wrap' }}>{t.summary}</pre>
              </div>
            ))}
          </div>

          <h2 style={{ marginTop: 20 }}>Transcript Segments (for debugging)</h2>
          <details>
            <summary>Show transcript</summary>
            <div style={{ display:'grid', gap: 8, marginTop: 10 }}>
              {result.transcript_segments?.map((s:any, idx:number)=> (
                <div key={idx} style={{ border:'1px solid #eee', borderRadius: 8, padding: 10 }}>
                  <div style={{ fontSize: 12, color:'#666' }}>
                    {secondsToHms(s.start)} - {secondsToHms(s.end)}
                  </div>
                  <div>{s.text}</div>
                </div>
              ))}
            </div>
          </details>

          {jobId && (
            <p style={{ marginTop: 16 }}>
              <a href={`/api/download/${jobId}`} target="_blank" rel="noreferrer">Download JSON result</a>
            </p>
          )}
        </div>
      )}
    </div>
  )
}
