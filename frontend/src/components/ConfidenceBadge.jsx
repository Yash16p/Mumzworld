import React from 'react';
import './ConfidenceBadge.css';

function ConfidenceBadge({ score }) {
  const percentage = Math.round(score * 100);
  
  let badgeClass = 'confidence-badge';
  let label = '';
  
  if (score >= 0.9) {
    badgeClass += ' high';
    label = 'High Confidence';
  } else if (score >= 0.7) {
    badgeClass += ' medium';
    label = 'Medium Confidence';
  } else {
    badgeClass += ' low';
    label = 'Low Confidence';
  }

  return (
    <div className={badgeClass}>
      <span className="confidence-label">{label}</span>
      <span className="confidence-score">{percentage}%</span>
    </div>
  );
}

export default ConfidenceBadge;
