
# MODELS.PY — PYDANTIC REQUEST/RESPONSE SCHEMAS

from pydantic import BaseModel, Field


# QUERY ENDPOINT — RAG vs Non-RAG


class QueryRequest(BaseModel):
    """What the user sends to the /query endpoint."""
    question: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        description="The user's support question",
        json_schema_extra={"example": "How do I get a refund for a cancelled flight?"}
    )


class RetrievedTicket(BaseModel):
    """A single ticket retrieved from the vector store."""
    tweet_id: str
    text: str
    response: str
    similarity_score: float


class QueryResponse(BaseModel):
    """What the /query endpoint returns."""
    question: str
    rag_answer: str
    non_rag_answer: str
    retrieved_tickets: list[RetrievedTicket]
    rag_latency_ms: float
    non_rag_latency_ms: float
    rag_cost_usd: float
    non_rag_cost_usd: float


# PREDICTION ENDPOINT — ML vs LLM Zero-Shot

class PredictionRequest(BaseModel):
    """What the user sends to the /predict endpoint."""
    text: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        description="The tweet text to classify",
        json_schema_extra={"example": "I need a refund immediately, this is unacceptable!"}
    )


class SinglePrediction(BaseModel):
    """Result from one prediction method (ML or LLM)."""
    method: str              # "ml" or "llm_zero_shot"
    prediction: str          # "urgent" or "normal"
    confidence: float        # 0.0 to 1.0
    latency_ms: float
    cost_usd: float


class PredictionResponse(BaseModel):
    """What the /predict endpoint returns."""
    text: str
    ml: SinglePrediction
    llm: SinglePrediction