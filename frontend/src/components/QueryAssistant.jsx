import React, { useState } from 'react';
import axios from 'axios';

export default function QueryAssistant({ token }) {
    const [query, setQuery] = useState('');
    const [result, setResult] = useState(null);

    async function handleQuery(e) {
        e.preventDefault();
        try {
            const res = await axios.post('http://localhost:8000/api/videos/query', { query }, {
                headers: { Authorization: `Bearer ${token}` }
            });
            setResult(res.data);
        } catch (err) {
            alert('Failed to get reply');
        }
    }

    return (
        <div className="card">
            <h4>AI Career Assistant</h4>
            <form onSubmit={handleQuery}>
                <input type="text" placeholder="Type your career-related question..." value={query} onChange={e => setQuery(e.target.value)} />
                <button className="btn" type="submit">Ask</button>
            </form>

            {result && (
                <div style={{ marginTop: 20 }}>
                    <h5>AI Reply:</h5>
                    <p>{result.chat_reply}</p>

                    {result.suggested_video && (
                        <>
                            <h5>Suggested YouTube Video:</h5>
                            <a href={result.suggested_video.url} target="_blank" rel="noreferrer">
                                {result.suggested_video.title} ({Math.floor(result.suggested_video.duration / 60)} min)
                            </a>
                        </>
                    )}
                </div>
            )}
        </div>
    );
}
