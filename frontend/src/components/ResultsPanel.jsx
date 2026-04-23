import AnswerComparison from "./AnswerComparison";
import SourceTickets from "./SourceTickets";
import PredictionComparison from "./PredictionComparison";

export default function ResultsPanel({ queryResult, predictResult }) {
  return (
    <div className="results-panel">
      <AnswerComparison
        ragAnswer={queryResult.rag_answer}
        nonRagAnswer={queryResult.non_rag_answer}
        ragLatency={queryResult.rag_latency_ms}
        nonRagLatency={queryResult.non_rag_latency_ms}
        ragCost={queryResult.rag_cost_usd}
        nonRagCost={queryResult.non_rag_cost_usd}
      />

      <SourceTickets tickets={queryResult.retrieved_tickets} />

      <PredictionComparison
        mlPrediction={predictResult.ml.prediction}
        llmPrediction={predictResult.llm.prediction}
        mlConfidence={predictResult.ml.confidence}
        llmConfidence={predictResult.llm.confidence}
        mlLatency={predictResult.ml.latency_ms}
        llmLatency={predictResult.llm.latency_ms}
        mlCost={predictResult.ml.cost_usd}
        llmCost={predictResult.llm.cost_usd}
      />
    </div>
  );
}