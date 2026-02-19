import React, { useState, useEffect } from 'react';
import axios from 'axios';
import FileUploader from './components/FileUploader';
import MarketingReport from './components/MarketingReport';
import ChatInterface from './components/ChatInterface';
import AdGenerator from './components/AdGenerator';
import './App.css'; 

function App() {
  const [sessionId, setSessionId] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  
  // 1. MASTER MODE: 'intelligence' (Upload/Chat) OR 'creative' (Image Gen)
  const [appMode, setAppMode] = useState('intelligence'); 
  
  // 2. SUB-VIEW for Intelligence Mode: 'upload' | 'report' | 'chat'
  const [docView, setDocView] = useState('upload'); 

  useEffect(() => {
    const initSession = async () => {
      try {
        const res = await axios.get('http://localhost:8000/api/session');
        setSessionId(res.data.session_id);
      } catch (err) {
        console.error("Backend offline? Is Uvicorn running?", err);
      }
    };
    initSession();
  }, []);

  const handleAnalysisComplete = (data) => {
    setAnalysisResult(data);
    setDocView('report'); // Go to report after upload
  };

  // Helper to jump from Chat straight to Image Gen
  const handleJumpToCreative = () => {
    setAppMode('creative');
  };

  return (
    <div className="app-container">
      <header>
        <h1>AdFlow AI</h1>
        <p className="subtitle">Industrial-Grade Marketing Intelligence</p>
      </header>

      {/* --- MASTER MODE SWITCHER --- */}
      <div className="mode-switcher">
        <button 
          className={`mode-btn ${appMode === 'intelligence' ? 'active' : ''}`}
          onClick={() => setAppMode('intelligence')}
        >
          🧠 Document Intelligence
        </button>
        <button 
          className={`mode-btn ${appMode === 'creative' ? 'active' : ''}`}
          onClick={() => setAppMode('creative')}
        >
          🎨 Creative Studio
        </button>
      </div>

      <main>
        {/* ========================================== */}
        {/* MODE 1: DOCUMENT INTELLIGENCE              */}
        {/* ========================================== */}
        <div style={{ display: appMode === 'intelligence' ? 'block' : 'none' }}>
          
          {/* Sub-Navigation (Only shows if a file is uploaded) */}
          {analysisResult && (
            <div className="view-tabs">
              <button 
                className={`tab-btn ${docView === 'report' ? 'active' : ''}`} 
                onClick={() => setDocView('report')}
              >
                📊 Audit Report
              </button>
              <button 
                className={`tab-btn ${docView === 'chat' ? 'active' : ''}`} 
                onClick={() => setDocView('chat')}
              >
                💬 Chat Memory
              </button>
            </div>
          )}

          {/* Sub-View: UPLOAD */}
          <div style={{ display: docView === 'upload' ? 'block' : 'none' }}>
            <FileUploader 
              sessionId={sessionId} 
              onAnalysisComplete={handleAnalysisComplete} 
            />
          </div>

          {/* Sub-View: REPORT */}
          <div style={{ display: docView === 'report' ? 'block' : 'none' }}>
            <MarketingReport report={analysisResult} />
            <div className="action-buttons">
              <button className="nav-btn primary" onClick={() => setDocView('chat')}>
                💬 Continue to Chat
              </button>
            </div>
          </div>

          {/* Sub-View: CHAT */}
          <div style={{ display: docView === 'chat' ? 'block' : 'none' }}>
            <ChatInterface sessionId={sessionId} />
            <div className="action-buttons">
              <button className="nav-btn" onClick={handleJumpToCreative}>
                🎨 Open Creative Studio
              </button>
            </div>
          </div>

        </div>

        {/* ========================================== */}
        {/* MODE 2: CREATIVE STUDIO (IMAGE GEN)        */}
        {/* ========================================== */}
        <div style={{ display: appMode === 'creative' ? 'block' : 'none' }}>
          <AdGenerator sessionId={sessionId} />
        </div>

      </main>
    </div>
  );
}

export default App;