import React, { useState } from 'react'
import axios from 'axios'

export default function MCQTest({ token, me }) {
  const [text, setText] = useState(''),
    [level, setLevel] = useState('basic'),
    [mcqs, setMcqs] = useState([]),
    [answers, setAnswers] = useState({}),
    [evaluation, setEvaluation] = useState(null);

  async function gen(e) {
    e.preventDefault();
    setEvaluation(null);
    setAnswers({}); // Clear previous answers
    try {
      const r = await axios.post('http://localhost:8000/api/mcq/generate', { text, level }, { headers: { Authorization: `Bearer ${token}` } });
      setMcqs(r.data.mcqs);
    } catch (err) {
      alert('Generate failed');
    }
  }

  function selectAns(i, idx) {
    // Keep consistent with string keys
    setAnswers(prev => ({ ...prev, [String(i)]: idx }));
  }

  async function submit() {
    // Create a simplified list of MCQs to send to the backend
    const simplifiedMcqs = mcqs.map(mcq => ({
      q: mcq.q,
      options: mcq.options,
      answer: typeof mcq.answer === 'string' ? parseInt(mcq.answer) : mcq.answer // Ensure integer
    }));

    const submissionData = {
      mcqs: simplifiedMcqs,
      answers: answers
    };

    console.log('Submitting:', JSON.stringify(submissionData, null, 2)); // Better debug log
    console.log('Answers object:', JSON.stringify(answers, null, 2)); // Better debug answers
    console.log('MCQs structure:', JSON.stringify(simplifiedMcqs, null, 2)); // Debug MCQs

    try {
      const r = await axios.post('http://localhost:8000/api/mcq/evaluate', submissionData, { headers: { Authorization: `Bearer ${token}` } });
      const newEvaluation = r.data.evaluation;
      setEvaluation(newEvaluation);
      // alert('Score: ' + newEvaluation.score + '/' + newEvaluation.total);
      await axios.post('http://localhost:8000/api/progress/update', { user_id: me._id, delta_score: newEvaluation.score, test_result: { score: newEvaluation.score, total: newEvaluation.total, level } }, { headers: { Authorization: `Bearer ${token}` } });
    } catch (err) {
      console.error('evaluation or progress update failed', err.response?.data || err);
      if (err.response?.status === 422) {
        console.error('422 Validation error details:', JSON.stringify(err.response.data, null, 2));
      }
      alert('Submission failed - check console for details');
    }
  }

  return (
    <div className="card">
      <h4>MCQ Generator</h4>
      <form onSubmit={gen}>
        <textarea placeholder="Paste transcript or notes here" value={text} onChange={e => setText(e.target.value)} style={{ height: 100 }} />
        <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
          <select value={level} onChange={e => setLevel(e.target.value)}>
            <option value="basic">Basic</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
          <button className="btn" type="submit">Generate MCQs</button>
        </div>
      </form>
      {mcqs.length > 0 && (
        <div style={{ marginTop: 12 }}>
          {mcqs.map((m, i) => (
            <div key={i} style={{ marginBottom: 12 }}>
              <div style={{ fontWeight: 700 }}>{i + 1}. {m.q}</div>
              {m.options.map((o, oi) => (
                <div key={oi} style={{ marginLeft: 8 }}>
                  <label  >
                    <input 
                      type="radio"
                      name={'q' + i}
                      checked={answers[String(i)] === oi} // Use string key consistently
                      onChange={() => selectAns(i, oi)}
                      disabled={evaluation !== null}
                    />
                    {o}
                  </label>
                </div>
              ))}
              {evaluation && (
                <div style={{ marginTop: 4, color: answers[String(i)] === m.answer ? 'green' : 'red' }}>
                  {answers[String(i)] === m.answer ? 'Correct!' : `Incorrect. Correct answer was: ${m.options[m.answer]}`}
                </div>
              )}
            </div>
          ))}
          <div style={{ display: 'flex', gap: 8 }}>
            <button className="btn" onClick={submit} disabled={evaluation !== null}>Submit Test</button>
          </div>
        </div>
      )}
      {evaluation && (
        <div style={{ marginTop: 20 }}>
          <h4>Test Results</h4>
          <p>
            Your score is: {evaluation.score} out of {evaluation.total}
          </p>
        </div>
      )}
    </div>
  );
}