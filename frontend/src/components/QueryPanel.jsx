export default function QueryPanel({ question, setQuestion, onSubmit, loading }) {
  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSubmit();
    }
  }

  return (
    <div className="query-panel">
      <textarea
        className="query-input"
        placeholder="Type a customer support question... (e.g. I want a refund for my cancelled flight!)"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        onKeyDown={handleKeyDown}
        rows={3}
      />
      <button
        className="submit-btn"
        onClick={onSubmit}
        disabled={loading || !question.trim()}
      >
        {loading ? "Analyzing..." : "Submit"}
      </button>
    </div>
  );
}