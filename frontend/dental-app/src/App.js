import React, { useState } from 'react';
import './App.css'; // Keep the default CSS for now

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [predictionImage, setPredictionImage] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleFileChange = (event) => {
    const file = event.target.files[0];
    if (file) {
      setSelectedFile(file);
      setImagePreview(URL.createObjectURL(file)); // Create a URL for image preview
      setPredictionImage(null); // Clear previous prediction
      setError(null); // Clear previous error
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError("Please select an image first.");
      return;
    }

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', selectedFile); // 'file' must match the parameter name in your FastAPI endpoint

    try {
      const response = await fetch('http://localhost:8000/predict', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
      }

      // The backend returns an image directly, so we get it as a Blob
      const imageBlob = await response.blob();
      setPredictionImage(URL.createObjectURL(imageBlob)); // Create URL for prediction image

    } catch (err) {
      console.error("Error during prediction:", err);
      setError(`Failed to get prediction: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Dental Cavity Detector</h1>
        <p>Upload a dental image to detect cavities.</p>

        <input type="file" accept="image/*" onChange={handleFileChange} />
        <button onClick={handleUpload} disabled={!selectedFile || loading}>
          {loading ? 'Detecting...' : 'Detect Cavities'}
        </button>

        {error && <p style={{ color: 'red' }}>Error: {error}</p>}

        <div style={{ display: 'flex', justifyContent: 'center', marginTop: '20px' }}>
          {imagePreview && (
            <div style={{ margin: '10px', textAlign: 'center' }}>
              <h3>Original Image</h3>
              <img src={imagePreview} alt="Original Preview" style={{ maxWidth: '400px', maxHeight: '400px', border: '1px solid #ccc' }} />
            </div>
          )}
          {predictionImage && (
            <div style={{ margin: '10px', textAlign: 'center' }}>
              <h3>Prediction Result</h3>
              <img src={predictionImage} alt="Prediction Result" style={{ maxWidth: '400px', maxHeight: '400px', border: '1px solid #ccc' }} />
            </div>
          )}
        </div>
      </header>
    </div>
  );
}

export default App;
