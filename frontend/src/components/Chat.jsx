import React, { useState, useRef } from 'react';

export default function Chat({ token, query, setQuery, onYouTubeClick }) {
  const [chat, setChat] = useState('');
  const [loading, setLoading] = useState(false);
  const evtSourceRef = useRef(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query) return;

    setChat('');
    setLoading(true);

    if (evtSourceRef.current) {
      evtSourceRef.current.close();
    }

    const url = `http://localhost:8000/api/chat/reply/stream`;

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ prompt: query })
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      setLoading(true);

      async function readStream() {
        let done = false;
        while (!done) {
          const { value, done: doneReading } = await reader.read();
          done = doneReading;
          if (value) {
            const chunk = decoder.decode(value);
            setChat((prev) => prev + chunk);
          }
        }
        setLoading(false);
      }

      readStream();
    } catch (err) {
      console.error('Chat streaming error:', err);
      setChat('Error generating reply.');
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <form onSubmit={handleSubmit} className="row">
        <input className='input-chat'
          type="text"
          placeholder="Ask a question..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button className="btn" type="submit"><i class="material-icons">send</i>
        </button>
      </form>
      {/* Conditionally render the YouTube button */}
      {query && <button className="btn" onClick={onYouTubeClick}>YouTube</button>}

      <div style={{ marginTop: 12 }}>
        {loading && <div className="loader"></div>}
        <div style={{ whiteSpace: 'pre-wrap', marginTop: 8 }}>{chat}</div>
      </div>
    </div>
  );
}