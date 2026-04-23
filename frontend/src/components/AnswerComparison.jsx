export default function AnswerComparison({
  ragAnswer, nonRagAnswer,
  ragLatency, nonRagLatency,
  ragCost, nonRagCost,
}) {
  return (
    <div className="section">
      <h2>Answer Comparison</h2>
      <div className="two-col">

        <div className="card">
          <div className="card-header rag">RAG Answer</div>
          <p className="answer-text">{ragAnswer}</p>
          <div className="card-meta">
            <span>⏱ {ragLatency?.toFixed(0)} ms</span>
            <span>💰 ${ragCost?.toFixed(5)}</span>
          </div>
        </div>

        <div className="card">
          <div className="card-header non-rag">Non-RAG Answer</div>
          <p className="answer-text">{nonRagAnswer}</p>
          <div className="card-meta">
            <span>⏱ {nonRagLatency?.toFixed(0)} ms</span>
            <span>💰 ${nonRagCost?.toFixed(5)}</span>
          </div>
        </div>

      </div>
    </div>
  );
}