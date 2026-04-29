import React, { useState } from 'react';
import axios from 'axios';
import './EvalsTab.css';

const API_URL = 'http://localhost:8000';

function EvalsTab() {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const runEvals = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_URL}/run-evals`);
      setResults(response.data);
    } catch (err) {
      console.error('Failed to run evals:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="evals-tab">
      <div className="evals-header">
        <h2>🧪 Evaluation Test Suite</h2>
        <p>Run automated tests to validate PDP generation quality</p>
        <button 
          onClick={runEvals} 
          disabled={loading}
          className="run-evals-button"
        >
          {loading ? '⏳ Running Tests...' : '▶️ Run Evaluation Tests'}
        </button>
      </div>

      {results && (
        <div className="evals-results">
          <div className="summary-cards">
            <div className="summary-card total">
              <div className="card-value">{results.summary.total}</div>
              <div className="card-label">Total Tests</div>
            </div>
            <div className="summary-card passed">
              <div className="card-value">{results.summary.passed}</div>
              <div className="card-label">Passed</div>
            </div>
            <div className="summary-card failed">
              <div className="card-value">{results.summary.failed}</div>
              <div className="card-label">Failed</div>
            </div>
            <div className="summary-card skipped">
              <div className="card-value">{results.summary.skipped}</div>
              <div className="card-label">Skipped</div>
            </div>
          </div>

          <div className="results-table-container">
            <table className="results-table">
              <thead>
                <tr>
                  <th>Status</th>
                  <th>Test Name</th>
                  <th>Type</th>
                  <th>Expected</th>
                  <th>Result</th>
                </tr>
              </thead>
              <tbody>
                {results.results.map((result, index) => (
                  <tr key={index} className={result.type}>
                    <td className="status-cell">
                      {result.passed === true && '✅'}
                      {result.passed === false && '❌'}
                      {result.passed === null && '⏭️'}
                    </td>
                    <td className="test-name">{result.name}</td>
                    <td>
                      <span className={`type-badge ${result.type}`}>
                        {result.type}
                      </span>
                    </td>
                    <td className="expected">{result.expected}</td>
                    <td className="result-status">{result.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {results.note && (
            <div className="eval-note">
              <strong>📝 Note:</strong> {results.note}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default EvalsTab;
