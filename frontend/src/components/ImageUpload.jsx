import React, { useState, useRef } from 'react';
import './ImageUpload.css';

function ImageUpload({ onUpload, disabled }) {
  const [preview, setPreview] = useState(null);
  const [optionalTitle, setOptionalTitle] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    processFile(file);
  };

  const processFile = (file) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedFile(file);
      
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleDragEnter = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      processFile(files[0]);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (selectedFile) {
      onUpload(selectedFile, optionalTitle);
    }
  };

  const handleReset = () => {
    setPreview(null);
    setSelectedFile(null);
    setOptionalTitle('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleBrowseClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="image-upload">
      <form onSubmit={handleSubmit}>
        <div className="upload-area">
          {!preview ? (
            <>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                disabled={disabled}
                className="file-input"
              />
              <div 
                className={`upload-placeholder ${isDragging ? 'dragging' : ''}`}
                onDragEnter={handleDragEnter}
                onDragLeave={handleDragLeave}
                onDragOver={handleDragOver}
                onDrop={handleDrop}
              >
                <div className="upload-icon">
                  <svg width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    <polyline points="17 8 12 3 7 8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    <line x1="12" y1="3" x2="12" y2="15" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  </svg>
                </div>
                <h3>Upload Product Image</h3>
                <p>Drag and drop your image here</p>
                <div className="upload-divider">
                  <span>or</span>
                </div>
                <button 
                  type="button" 
                  onClick={handleBrowseClick} 
                  className="browse-button"
                  disabled={disabled}
                >
                  📁 Browse Files
                </button>
                <span className="upload-hint">PNG, JPG, WEBP up to 10MB</span>
              </div>
            </>
          ) : (
            <div className="preview-container">
              <img src={preview} alt="Preview" className="preview-image" />
              <button type="button" onClick={handleReset} className="reset-button" disabled={disabled}>
                ✕ Change Image
              </button>
            </div>
          )}
        </div>

        {selectedFile && (
          <div className="form-group">
            <label htmlFor="optional-title">
              💡 Optional Product Title (helps improve accuracy)
            </label>
            <input
              id="optional-title"
              type="text"
              value={optionalTitle}
              onChange={(e) => setOptionalTitle(e.target.value)}
              placeholder="e.g., Baby Bottle 250ml, Stroller for Newborns"
              disabled={disabled}
              className="text-input"
            />
          </div>
        )}

        {selectedFile && (
          <button
            type="submit"
            disabled={disabled}
            className="submit-button"
          >
            {disabled ? (
              <>
                <span className="button-spinner"></span>
                Generating...
              </>
            ) : (
              <>✨ Generate Bilingual PDP</>
            )}
          </button>
        )}
      </form>
    </div>
  );
}

export default ImageUpload;
