import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function Auth({ onLogin, initialStep }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [otp, setOtp] = useState('');
  const [step, setStep] = useState(initialStep || 'register');

  useEffect(() => {
    setStep(initialStep || 'register');
  }, [initialStep]);

  async function register(e) {
    e.preventDefault();
    try {
      await axios.post('http://localhost:8000/api/auth/register', { email, password });
      alert('Registered. OTP sent (or printed in backend).');
      setStep('verify');
    } catch (err) {
      console.error('Register error:', err?.response?.data || err);   //new line
      alert(err?.response?.data?.detail || err?.message || 'Register failed');   //new line
    }
  }

  async function verify(e) {
    e.preventDefault();
    try {
      await axios.post('http://localhost:8000/api/auth/verify-otp', null, { params: { email, otp } });
      alert('Verified. Please login.');
      setStep('login');
    } catch (err) {
      console.error('Verify OTP error:', err?.response?.data || err);
      alert(err?.response?.data?.detail || err?.message || 'Verify failed');
    }
  }

  async function resendOtp() {
    try {
      await axios.post('http://localhost:8000/api/auth/resend-otp', null, { params: { email } });
      alert('OTP resent to your email (or backend console if SMTP off).');
    } catch (err) {
      console.error('Resend OTP error:', err?.response?.data || err);
      alert(err?.response?.data?.detail || err?.message || 'Resend failed');
    }
  }

  async function login(e) {
    e.preventDefault();
    try {
      const r = await axios.post('http://localhost:8000/api/auth/login', { email, password });
      onLogin(r.data.access_token);
    } catch (err) {
      console.error('Login error:', err?.response?.data || err);
      alert(err?.response?.data?.detail || err?.message || 'Login failed');
    }
  }

  return (
    <div className="auth-card">
      {step === "register" && (
        <form className='login-form' onSubmit={register}>
          <h3 style={{fontSize: "24px"}} className='title'>Create account</h3>
          <input className="input-field" type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} />
          <input className="input-field" type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} style={{ marginTop: 8 }} />
          <div style={{ display: "flex", gap: 8, marginLeft: 35, marginTop: 8 }}>
            <button className="btn" type="submit">Register</button>
            <button type="button"   className="btn" onClick={() => setStep('login')} style={{ background: "#ddd", color: "#a900f1ff" }}>
              Have account? Login
            </button>
          </div>
        </form>
      )}

      {step === "verify" && (
        <form onSubmit={verify}>
          <h3>Verify OTP</h3>
          <input className="input-field" type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} />
          <input className="input-field" placeholder="OTP" value={otp} onChange={e => setOtp(e.target.value)} style={{ marginTop: 8 }} />
          <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
            <button className="btn" type="submit">Verify</button>
            <button type="button" className="btn" onClick={resendOtp} style={{ background: "#ddd", color: "#a900f1ff" }}>Resend OTP</button>
          </div>
        </form>
      )}

      {step === "login" && (
        <form style={{ textAlign: "center" }} className='login-form' onSubmit={login}>
          <div>
            <h3 className='welcome'>
              Welcome to METORA.ai Your Smart Learning Companion!
              Start your learning journey now with METORA.ai!
            </h3>
          </div>
          <div>
            <h3 style={{ textAlign: "center" }} className='title'>Login</h3>
            <input className="input-field" type="email" placeholder="Enter your mail id here......" value={email} onChange={e => setEmail(e.target.value)} />
            <input className="input-field" type="password" placeholder="Enter your Password here......" value={password} onChange={e => setPassword(e.target.value)} style={{ marginTop: 8 }} />
            <div style={{ marginTop: 8 }}>
              <button className="btn" type="submit">Login</button>
            </div>
          </div>

        </form>
      )}
    </div>
  )
}
