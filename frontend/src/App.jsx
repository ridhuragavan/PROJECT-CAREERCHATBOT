import React, { useState, useEffect } from 'react';
import Auth from './components/Auth';
import VideoSearch from './components/VideoSearch';
import MCQTest from './components/MCQTest';
import Chat from './components/Chat';
import axios from 'axios';
import JobPortal from './components/jobPortal/JobPortal';



export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || null);
  const [me, setMe] = useState(null);
  const [authStep, setAuthStep] = useState(null); // null, 'login', 'register'
  const [query, setQuery] = useState(''); // New state for shared search query
  const [view, setView] = useState('chat'); // New state to control the active view

  useEffect(() => {
    if (token) {
      axios
        .get('http://localhost:8000/api/auth/me', {
          headers: { Authorization: `Bearer ${token}` },
        })
        .then((r) => setMe(r.data))
        .catch(() => {
          localStorage.removeItem('token');
          setToken(null);
          setMe(null);
        });
    } else {
      setMe(null);
    }
  }, [token]);

  // Render logic remains the same for Auth forms and hero section

  return (
    <div className="container" style={{ padding: 20 }}>
      <header className="app-header" style={{ marginBottom: 2 }}>
        <h1 className='title'><img src="logo.jpg" alt="Website Logo" className="logo" />MENTORIX</h1>
        {token && (
          <button
            className="btn"
            onClick={() => {
              localStorage.removeItem('token');
              setToken(null);
              setMe(null);
            }}
          >
            <i class="material-icons">logout</i>
          </button>
        )}
      </header>

      {(!token && authStep) && (
        <Auth
          onLogin={(t) => {
            localStorage.setItem('token', t);
            setToken(t);
            setAuthStep(null);
          }}
          initialStep={authStep}
        />
      )}

      {!token && !authStep && (
        <main>
          <section className="hero">
            <div className="hero-text">
              <nav className="nav-links">
                <a className="tag" href="#features">Features</a>
                <a className="tag" href="#about">About</a>
              </nav>
              <span className="badge"><i className="fas fa-book"></i> AI-Powered Learnings</span>
              <h1 className='heading'>
                Transform Your Learning with <span className="highlight">Mentorix.ai</span>
              </h1>
              <p className='para'>
                Discover personalized educational content, get AI-powered video
                summaries, and test your knowledge with interactive MCQs. Experience
                the future of learning.
              </p>
              <div className="hero-buttons">
                <button className="btn-primary" onClick={() => setAuthStep('register')}>
                  Register
                </button>
                <button className="btn-outline" onClick={() => setAuthStep('login')}>
                  Login
                </button>
              </div>
            </div>
            <div className="hero-image">
              <img src="hero-image.jpg" alt="AI Learning" />
            </div>
          </section>
          <section className="features" id="features">
            <h2 className='features-heading'>Features</h2>
            <p className="footer-description">
              Revolutionizing online learning through AI-powered video recommendations, interactive testing, and personalized educational experiences.
            </p>
            <div className='contentof-features'>
              <div className="footer-section">
                <div className="footer-list">
                  <div className='platform-components'>
                    <h4 className='features-heading'>
                      Email Verification
                    </h4>
                    <p className='para'>
                      Secure user login using JSON Web Tokens and email-based OTP to verify user identity.
                    </p>
                  </div>
                  <div className='platform-components'>
                    <h4 className='features-heading'>
                      Interactive MCQs
                    </h4>
                    <p className='para'>
                      Test your knowledge with interactive multiple-choice questions tailored to your learning path.
                    </p>
                  </div>
                  <div className='platform-components'>
                    <h4 className='features-heading'>
                      YouTube Integration
                    </h4>
                    <p className='para'>
                      This website suggests videos based on your learning preferences using the YouTube Data API.
                    </p>
                  </div>
                  <div className='platform-components'>
                    <h4 className='features-heading'>
                      AI Integration
                    </h4>
                    <p className='para'>
                      Generate multiple-choice questions (MCQs) based on video content summary.
                    </p>
                  </div>
                  <div className='platform-components'>
                    <h4 className='features-heading'>
                      User Progress Tracking
                    </h4>
                    <p className='para'>
                      Track user progress and implement level gating to enhance the learning experience.
                    </p>
                  </div>
                  <div className='platform-components'>
                    <h4 className='features-heading'>
                      Limited interactions
                    </h4>
                    <p className='para'>
                      This website implements rate limiting to prevent the learning pressure to the users.
                    </p>
                  </div>
                </div>
              </div>

            </div>
          </section>
          <section className="about" id="about">
            <h2 className='features-heading'>About Us</h2>
            <p className="footer-description">
              Mentorix.ai is an innovative AI-powered educational platform designed to transform online 
              learning by providing intelligent AI chat interaction, video recommendations, automated content summarization,
               and interactive MCQ testing.
              Our mission is to empower learners by delivering personalized educational content,
               enabling seamless learning experiences, and supporting career growth with adaptive 
               learning paths.
            </p>
            <div className="footer-bottom">
              <p>© 2025 Mentorix.ai . All rights reserved. Built with AI-powered technology.</p>
            </div>
          </section>
        </main>
      )}

      {/* Main content if logged in */}
      {token && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
          {/* View switching logic */}
          <div style={{ display: 'flex', gap: 10, marginBottom: 20 }}>
            <button className="btn" onClick={() => setView('chat')}>Chat</button>
            <button className="btn" onClick={() => setView('videos')}>Videos</button>
            <button className="btn" onClick={() => setView('mcq')}>MCQ Test</button>
          </div>

          {view === 'chat' && (
            <Chat
              token={token}
              query={query}
              setQuery={setQuery}
              onYouTubeClick={() => setView('videos')}
            />
          )}

          {view === 'videos' && (
            <VideoSearch
              token={token}
              query={query}
              setQuery={setQuery}
            />
          )}

          {view === 'mcq' && (
            <MCQTest token={token} me={me} />
          )}
          {/* <JobPortal /> */}
        </div>
      )}
    </div>
  );
}