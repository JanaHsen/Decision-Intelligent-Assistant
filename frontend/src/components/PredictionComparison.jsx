export default function PredictionComparison({
  mlPrediction, llmPrediction,
  mlConfidence, llmConfidence,
  mlLatency, llmLatency,
  mlCost, llmCost,
}) {
  return (
    <div className="section">
      <h2>Priority Prediction Comparison</h2>
      <div className="two-col">

        <div className="card">
          <div className="card-header ml">ML Model (Random Forest + TF-IDF)</div>
          <div className={`prediction-badge ${mlPrediction}`}>
            {mlPrediction?.toUpperCase()}
          </div>
          <div className="card-meta">
            <span>Confidence: {(mlConfidence * 100).toFixed(1)}%</span>
            <span>⏱ {mlLatency?.toFixed(0)} ms</span>
            <span>💰 ${mlCost?.toFixed(5)}</span>
          </div>
        </div>

        <div className="card">
          <div className="card-header llm">LLM Zero-Shot (Claude)</div>
          <div className={`prediction-badge ${llmPrediction}`}>
            {llmPrediction?.toUpperCase()}
          </div>
          <div className="card-meta">
            <span>Confidence: {(llmConfidence * 100).toFixed(1)}%</span>
            <span>⏱ {llmLatency?.toFixed(0)} ms</span>
            <span>💰 ${llmCost?.toFixed(5)}</span>
          </div>
        </div>

      </div>
    </div>
  );
}