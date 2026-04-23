import { useState } from "react";
import axios from "axios";
import QueryPanel from "./components/QueryPanel";
import ResultsPanel from "./components/ResultsPanel";
import "./App.css";

const API_BASE = "/api";

export default function App() {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [queryResult, setQueryResult] = useState(null);
  const [predictResult, setPredictResult] = useState(null);
  const [error, setError] = useState(null);

  async function handleSubmit() {
    if (!question.trim()) return;
    setLoading(true);
    setError(null);
    setQueryResult(null);
    setPredictResult(null);

    try {
      const [queryRes, predictRes] = await Promise.all([
        axios.post(`${API_BASE}/query/`, { question }),
        axios.post(`${API_BASE}/predict/`, { text: question }),
      ]);
      setQueryResult(queryRes.data);
      setPredictResult(predictRes.data);
    } catch (err) {
      setError("Backend error — is the server running?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Decision Intelligence Assistant</h1>
        <p>AI-powered customer support with RAG vs non-RAG comparison</p>
      </header>

      <QueryPanel
        question={question}
        setQuestion={setQuestion}
        onSubmit={handleSubmit}
        loading={loading}
      />

      {error && <div className="error-banner">{error}</div>}

      {queryResult && predictResult && (
        <ResultsPanel
          queryResult={queryResult}
          predictResult={predictResult}
        />
      )}
    </div>
  );
}