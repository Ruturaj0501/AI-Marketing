import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';

const FileUploader = ({ sessionId, onAnalysisComplete }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);

  const onDrop = async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setUploading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('session_id', sessionId);

    try {
      const response = await axios.post('http://localhost:8000/api/ingest', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      onAnalysisComplete(response.data.analysis);
    } catch (err) {
      console.error(err);
      setError("Upload failed. Is backend running?");
    } finally {
      setUploading(false);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({ 
    onDrop, 
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.presentationml.presentation': ['.pptx'],
      'image/*': ['.png', '.jpg', '.jpeg']
    }
  });

  return (
    <div className="uploader-wrapper">
      <div 
        {...getRootProps()} 
        className={`uploader-container ${isDragActive ? 'active' : ''}`}
      >
        <input {...getInputProps()} />
        
        {uploading ? (
          <div>
            <div className="loader"></div>
            <p>Analyzing document...</p>
          </div>
        ) : (
          <div>
            <span className="upload-icon">📂</span>
            <p><strong>Drag & drop</strong> your marketing assets here</p>
            <p style={{ fontSize: '0.9rem', color: '#666' }}>PDF, PPTX, or Images</p>
          </div>
        )}
      </div>

      {error && <p style={{ color: 'red' }}>{error}</p>}
    </div>
  );
};

export default FileUploader;