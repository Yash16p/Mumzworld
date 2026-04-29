import React from 'react';
import ConfidenceBadge from './ConfidenceBadge';
import './PDPCard.css';

function PDPCard({ data, language }) {
  const isArabic = language === 'ar';
  const title = isArabic ? data.title_ar : data.title_en;
  const bullets = isArabic ? data.bullets_ar : data.bullets_en;
  const langLabel = isArabic ? 'العربية' : 'English';

  const copyToClipboard = (text, field) => {
    navigator.clipboard.writeText(text);
    // Simple feedback (you could add a toast notification here)
    alert(`${field} copied to clipboard!`);
  };

  return (
    <div className={`pdp-card ${isArabic ? 'rtl' : 'ltr'}`}>
      <div className="card-header">
        <h2>{langLabel}</h2>
        <ConfidenceBadge score={data.confidence_score} />
      </div>

      <div className="card-content">
        <div className="field-group">
          <div className="field-header">
            <label>Title</label>
            <button
              className="copy-button"
              onClick={() => copyToClipboard(title, 'Title')}
              title="Copy to clipboard"
            >
              📋
            </button>
          </div>
          <div className="field-value title-value">
            {title}
          </div>
        </div>

        <div className="field-group">
          <div className="field-header">
            <label>Bullet Points</label>
            <button
              className="copy-button"
              onClick={() => copyToClipboard(bullets.join('\n'), 'Bullets')}
              title="Copy to clipboard"
            >
              📋
            </button>
          </div>
          <ul className="bullets-list">
            {bullets.map((bullet, index) => (
              <li key={index}>{bullet}</li>
            ))}
          </ul>
        </div>

        <div className="metadata-grid">
          <div className="metadata-item">
            <label>Age Range</label>
            <span className="badge age-badge">{data.age_range}</span>
          </div>
          <div className="metadata-item">
            <label>Category</label>
            <span className="badge category-badge">{data.category}</span>
          </div>
        </div>

        {data.uncertainty_flags && data.uncertainty_flags.length > 0 && (
          <div className="uncertainty-section">
            <label>⚠️ Uncertainty Flags</label>
            <div className="uncertainty-tags">
              {data.uncertainty_flags.map((flag, index) => (
                <span key={index} className="uncertainty-tag">
                  {flag}
                </span>
              ))}
            </div>
          </div>
        )}

        {data.rag_sources && data.rag_sources.length > 0 && (
          <div className="rag-sources-section">
            <label>🔍 Style grounded in:</label>
            <div className="rag-sources-text">
              {data.rag_sources.join(' · ')}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default PDPCard;
