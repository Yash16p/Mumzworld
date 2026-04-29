import { useState } from 'react';
import axios from 'axios';
import ImageUpload from './components/ImageUpload';
import PDPCard from './components/PDPCard';
import EvalsPanel from './components/EvalsPanel';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [tab, setTab] = useState('generator');
  const [loading, setLoading] = useState(false);
  const [pdpData, setPdpData] = useState(null);
  const [error, setError] = useState(null);
  const [processingTime, setProcessingTime] = useState(null);

  const handleImageUpload = async (file, optionalTitle) => {
    setLoading(true);
    setError(null);
    setPdpData(null);
    setProcessingTime(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      if (optionalTitle) {
        formData.append('optional_title', optionalTitle);
      }

      const response = await axios.post(`${API_URL}/generate-pdp`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      if (response.data.success) {
        setPdpData(response.data.data);
        setProcessingTime(response.data.processing_time_ms);
      } else {
        setError(response.data.error || 'Failed to generate PDP - this may not be a baby/kids product, or the image quality is too low');
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Network error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>
          <span className="logo">🍼</span>
          Mumzworld PDP Generator
        </h1>
        <p>AI-Powered Bilingual Product Descriptions</p>
        <div className="subtitle">
          <span>✨ Powered by Gemini Vision</span>
          <span>•</span>
          <span>🌍 English + Arabic</span>
        </div>
        
        {/* Tab Navigation */}
        <div className="tab-navigation">
          <button
            onClick={() => setTab('generator')}
            className={`tab-button ${tab === 'generator' ? 'active' : ''}`}
          >
            PDP Generator
          </button>
          <button
            onClick={() => setTab('evals')}
            className={`tab-button ${tab === 'evals' ? 'active' : ''}`}
          >
            Evals
          </button>
        </div>
        
        {tab === 'generator' && (
          <div className="features-section">
            <div className="feature-card">
              <div className="icon">🎯</div>
              <h3>3-Stage Pipeline</h3>
              <p>Extract → RAG → Generate</p>
            </div>
            <div className="feature-card">
              <div className="icon">🌐</div>
              <h3>Native Bilingual</h3>
              <p>Not translated</p>
            </div>
            <div className="feature-card">
              <div className="icon">📊</div>
              <h3>Confidence Score</h3>
              <p>Quality assured</p>
            </div>
            <div className="feature-card">
              <div className="icon">⚡</div>
              <h3>Fast Generation</h3>
              <p>Under 30 seconds</p>
            </div>
          </div>
        )}
      </header>

      <main className="main-content">
        {tab === 'generator' && (
          <>
            <section className="upload-section">
              <ImageUpload onUpload={handleImageUpload} disabled={loading} />
          
          {loading && (
            <div className="loading-state">
              <div className="spinner"></div>
              <p>🔍 Analyzing product image with Gemini Vision...</p>
              <p style={{ fontSize: '0.9rem', opacity: 0.7, marginTop: '0.5rem' }}>
                Extracting attributes and generating bilingual copy...
              </p>
            </div>
          )}

          {error && (
            <div className="error-message">
              <strong>⚠️ Error:</strong> {error}
            </div>
          )}

          {processingTime && (
            <div className="processing-time">
              ⚡ Generated in {(processingTime / 1000).toFixed(2)}s
            </div>
          )}
        </section>

        {pdpData && (
          <section className="results-section">
            <PDPCard data={pdpData} language="en" />
            <PDPCard data={pdpData} language="ar" />
          </section>
        )}
        </>
        )}

        {tab === 'evals' && <EvalsPanel />}
      </main>
      
      <footer className="app-footer">
        <p>💡 For developers: Run <code>python backend/evals.py</code> to execute test suite</p>
      </footer>
    </div>
  );
}

export default App;
