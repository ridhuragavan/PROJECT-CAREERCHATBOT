import React, { useState, useEffect } from 'react'
import axios from 'axios'

export default function VideoSearch({ token, query }) {
  const [results, setResults] = useState([])
  const [selected, setSelected] = useState(null)
  const [summary, setSummary] = useState(null)

  useEffect(() => {
    if (query) {
      search();
    }
  }, [query]);

  async function search() {
    setSummary(null)
    try {
      const r = await axios.post(
        'http://localhost:8000/api/videos/search',
        { query, lang: 'en' },
        { headers: { Authorization: `Bearer ${token}` } }
      )
      setResults(r.data.results)
    } catch (err) {
      alert('Search error')
    }
  }

  async function summarize(url) {
    setSummary({ loading: true })
    try {
      const r = await axios.post(
        'http://localhost:8000/api/videos/summarize',
        { url }, // Matches backend
        { headers: { Authorization: `Bearer ${token}` } }
      )
      setSummary(r.data) // r.data contains topic, subtopics, points
    } catch (err) {
      setSummary({ error: 'Summarize failed' })
    }
  }

  // Helper function to extract the video ID
  const getVideoId = (url) => {
    const urlParams = new URLSearchParams(new URL(url).search);
    return urlParams.get('v');
  };

  return (
    <div>
      <div className="card">
        <h4>Results for: "{query}"</h4>
        {results.length === 0 && <div className="loader"></div>}
        {results.map((r, i) => (
          <div key={i} className="result" onClick={() => { setSelected(r); setSummary(null) }}>
            <div style={{ fontWeight: 500 }}>{r.title}</div>
            <div className="muted">{r.views} views</div>
          </div>
        ))}
      </div>

      <div style={{ marginTop: 12 }} className="card">
        {selected ? (
          <div>
            {/* The YouTube embed iframe with the 'allow' attribute */}
            <div className="video-player" style={{ position: 'relative', paddingBottom: '56.25%', height: 0 }}>
              <iframe
                title="youtube-player"
                src={`https://www.youtube.com/embed/${getVideoId(selected.url)}`}
                frameBorder="0"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowFullScreen
                style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%' }}
              ></iframe>
            </div>

            <h4 style={{ marginTop: 16 }}>{selected.title}</h4>
            <div className="muted">{selected.views} views</div>

            <div style={{ marginTop: 8 }}>
              <button className="btn" onClick={() => summarize(selected.url)}>Summarize</button>
            </div>

            {summary && (
              <div style={{ marginTop: 16 }}>
                {summary.loading && <div className="muted">Summarizing...</div>}
                {summary.error && <div style={{ color: "red" }}>{summary.error}</div>}
                {!summary.loading && !summary.error && (
                  <div>
                    <h4>Summary</h4>
                    <p><b>Topic:</b> {summary.topic}</p>
                    <p><b>Subtopics:</b></p>
                    <ul>
                      {summary.subtopics?.map((s, i) => <li key={i}>{s}</li>)}
                    </ul>
                    <p><b>Details:</b></p>
                    <ul>
                      {summary.points?.map((p, i) => <li key={i}>{p}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        ) : (
          <div className="muted">Select a video</div>
        )}
      </div>
    </div>
  )
}