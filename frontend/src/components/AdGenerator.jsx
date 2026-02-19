import React, { useState } from 'react';
import axios from 'axios';

const AdGenerator = ({ sessionId }) => {
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [imageUrl, setImageUrl] = useState(null);
  const [error, setError] = useState('');

  const handleGenerate = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:8000/api/generate-image', {
        prompt: prompt,
        session_id: sessionId || 'default_session'
      });
      
      setImageUrl(response.data.image_data);
    } catch (err) {
      console.error(err);
      setError(
        err.response?.data?.detail || "Failed to generate image. The model might be loading."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="generator-card">
      <div className="report-header">
        🎨 Generate Ad Creative
      </div>
      
      <div className="generator-content">
        <input
          type="text"
          className="prompt-input"
          placeholder="Describe your ad (e.g., A cinematic shot of an action figure figurine, or an abstract playlist cover...)"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          disabled={loading}
          onKeyDown={(e) => e.key === 'Enter' && handleGenerate()}
        />
        
        <button
          className="generate-btn"
          onClick={handleGenerate}
          disabled={loading || !prompt.trim()}
        >
          {loading ? 'Painting your creative...' : 'Generate Image'}
        </button>

        {error && <p className="error-text">{error}</p>}

        {loading && (
          <div className="image-placeholder">
            <div className="loader"></div>
            <p style={{ marginTop: '15px' }}>This takes about 10-20 seconds...</p>
          </div>
        )}

        {imageUrl && !loading && (
          <div className="image-result">
            <img src={imageUrl} alt="Generated AI Creative" />
          </div>
        )}
      </div>
    </div>
  );
};

export default AdGenerator;