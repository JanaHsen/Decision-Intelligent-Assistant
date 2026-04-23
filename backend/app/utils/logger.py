
# LOGGER.PY — STRUCTURED LOGGING SETUP

import logging
import json
from datetime import datetime
from pathlib import Path
from app.core.config import get_settings


def setup_logger() -> logging.Logger:
    """
    Create and configure the application logger.
    Writes structured JSON logs to both file and console.
    """
    settings = get_settings()

    # Ensure log directory exists
    log_dir = Path(settings.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    # Log file named by date — one file per day
    log_file = log_dir / f"{datetime.now().strftime('%Y-%m-%d')}.log"

    # Create logger
    logger = logging.getLogger("decision_intelligence")
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers if logger is called multiple times
    if logger.handlers:
        return logger

    
    # FILE HANDLER — writes JSON to logs/YYYY-MM-DD.log
  
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(JSONFormatter())

  
    # CONSOLE HANDLER — writes readable output to terminal
  
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


class JSONFormatter(logging.Formatter):
    """
    Custom formatter that writes each log entry as a JSON object.
    Makes logs machine-readable for future analysis.
    """

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level":     record.levelname,
            "message":   record.getMessage(),
        }

        # If extra data was passed, merge it into the log entry
        if hasattr(record, "extra"):
            log_entry.update(record.extra)

        return json.dumps(log_entry)


def log_query(
    logger: logging.Logger,
    query: str,
    retrieved_ids: list,
    similarity_scores: list,
    rag_answer: str,
    non_rag_answer: str,
    rag_latency_ms: float,
    non_rag_latency_ms: float,
    rag_cost_usd: float,
    non_rag_cost_usd: float,
) -> None:
    """Log a full RAG query event."""
    logger.info(
        "query_event",
        extra={
            "extra": {
                "event":             "query",
                "query":             query,
                "retrieved_ids":     retrieved_ids,
                "similarity_scores": similarity_scores,
                "rag_answer":        rag_answer[:200],
                "non_rag_answer":    non_rag_answer[:200],
                "rag_latency_ms":    rag_latency_ms,
                "non_rag_latency_ms": non_rag_latency_ms,
                "rag_cost_usd":      rag_cost_usd,
                "non_rag_cost_usd":  non_rag_cost_usd,
            }
        }
    )


def log_prediction(
    logger: logging.Logger,
    text: str,
    ml_prediction: str,
    ml_confidence: float,
    ml_latency_ms: float,
    llm_prediction: str,
    llm_confidence: float,
    llm_latency_ms: float,
    llm_cost_usd: float,
) -> None:
    """Log a full prediction event."""
    logger.info(
        "prediction_event",
        extra={
            "extra": {
                "event":          "prediction",
                "text":           text[:200],
                "ml_prediction":  ml_prediction,
                "ml_confidence":  ml_confidence,
                "ml_latency_ms":  ml_latency_ms,
                "llm_prediction": llm_prediction,
                "llm_confidence": llm_confidence,
                "llm_latency_ms": llm_latency_ms,
                "llm_cost_usd":   llm_cost_usd,
            }
        }
    )


def log_error(
    logger: logging.Logger,
    event: str,
    error: str,
    context: dict = {}
) -> None:
    """Log an error event."""
    logger.error(
        "error_event",
        extra={
            "extra": {
                "event":   event,
                "error":   error,
                "context": context,
            }
        }
    )