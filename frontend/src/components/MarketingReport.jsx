import React from 'react';
import ReactMarkdown from 'react-markdown';

const MarketingReport = ({ report }) => {
  if (!report) return null;

  return (
    <div className="report-card">
      <div className="report-header">
        Phase 1: Strategic Audit
      </div>
      
      <div className="report-content">
        <ReactMarkdown>{report}</ReactMarkdown>
      </div>
    </div>
  );
};

export default MarketingReport;