import React, { useState } from 'react';
import axios from 'axios';
import './App.css'; 

function App() {
  const [text, setText] = useState("I am feeling so stressed about this hackathon!");
  const [audioFile, setAudioFile] = useState(null);
  const [imageFile, setImageFile] = useState(null); 

  const [results, setResults] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAudioFileChange = (event) => {
    setAudioFile(event.target.files[0]);
  };

  const handleImageFileChange = (event) => { 
    setImageFile(event.target.files[0]);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!text || !audioFile || !imageFile) { 
      setError("Please provide text, an audio file, AND an image file.");
      return;
    }

    setIsLoading(true);
    setResults(null);
    setError(null);

    const formData = new FormData();
    formData.append("text_input", text);
    formData.append("audio_file", audioFile);
    formData.append("image_file", imageFile); 

    try {
      const response = await axios.post(
        "http://localhost:8000/predict/advanced_multimodal", 
        formData, 
        {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        }
      );

      setResults(response.data); 

    } catch (err) {
      let errorMsg = err.response ? err.response.data.detail : "An unknown error occurred. Is the backend running?";
      setError(errorMsg);
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const formatScores = (scores) => {
    if (!scores) return <ul><li>No data</li></ul>;
    return (
      <ul>
        {Object.entries(scores)
          .sort(([, a], [, b]) => b - a)
          .map(([label, score]) => (
            <li key={label}>
              <strong>{label}:</strong> {Math.round(score * 100)}%
            </li>
          ))}
      </ul>
    );
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Emotion-AI (Advanced)</h1>
        <p>Full Multi-Modal Tracker (Text + Voice + Face)</p>
      </header>

      <main className="App-main">
        <form onSubmit={handleSubmit} className="input-form">

          <div className="form-group">
            <label htmlFor="text-input">1. How are you feeling? (Text)</label>
            <textarea
              id="text-input"
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows="3"
            />
          </div>

          <div className="form-group">
            <label htmlFor="audio-input">2. Upload a voice clip (Audio)</label>
            <input
              type="file"
              id="audio-input"
              accept="audio/*"
              onChange={handleAudioFileChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="image-input">3. Upload a selfie (Face)</label>
            <input
              type="file"
              id="image-input"
              accept="image/*"
              onChange={handleImageFileChange}
            />
          </div>

          <button type="submit" disabled={isLoading}>
            {isLoading ? "Analyzing All Models..." : "Run Advanced Analysis"}
          </button>
        </form>

        {error && <div className="results-card error"><strong>Error:</strong> {error}</div>}

        {results && (
          <div className="results-card">
            <h2>Analysis Complete</h2>
            <div className="dominant-emotion">
              Final Fused Emotion: <strong>{results.dominant_fused_emotion}</strong>
            </div>

            <h3>Fused Scores (Weighted)</h3>
            <div className="result-box-fused">
              {formatScores(results.fused_scores)}
            </div>

            <hr />
            <h3>Individual Model Analysis</h3>
            <div className="results-grid">
              <div className="result-box">
                <h4>Text Input</h4>
                <p>Dominant: <strong>{results.modality_inputs.text.dominant_emotion}</strong></p>
                {formatScores(results.modality_inputs.text.scores)}
              </div>
              <div className="result-box">
                <h4>Voice Input (Mock)</h4>
                <p>Dominant: Mode.<strong>{results.modality_inputs.voice.dominant_emotion}</strong></p>
                {formatScores(results.modality_inputs.voice.scores)}
              </div>
              <div className="result-box">
                <h4>Face Input</h4>
                <p>Dominant: <strong>{results.modality_inputs.face.dominant_emotion}</strong></p>
                {formatScores(results.modality_inputs.face.scores)}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;