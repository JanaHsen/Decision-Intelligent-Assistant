
# QUERY.PY — RAG AND NON-RAG ANSWER ENDPOINTS

from fastapi import APIRouter, Depends
from app.schemas.models import QueryRequest, QueryResponse, RetrievedTicket
from app.services.retrieval import TicketRetriever
from app.services.generation import LLMGenerator
from app.utils.logger import setup_logger, log_query, log_error

router = APIRouter(prefix="/query", tags=["Query"])


# DEPENDENCY SINGLETONS


_retriever = None
_generator = None
_logger = None


def get_retriever() -> TicketRetriever:
    global _retriever
    if _retriever is None:
        _retriever = TicketRetriever()
    return _retriever


def get_generator() -> LLMGenerator:
    global _generator
    if _generator is None:
        _generator = LLMGenerator()
    return _generator


def get_logger():
    global _logger
    if _logger is None:
        _logger = setup_logger()
    return _logger



# ENDPOINT


@router.post("/", response_model=QueryResponse)
async def query_support(
    request: QueryRequest,
    retriever: TicketRetriever = Depends(get_retriever),
    generator: LLMGenerator = Depends(get_generator),
    logger=Depends(get_logger),
):
    """
    Full RAG pipeline:
    1. Retrieve similar past tickets
    2. Generate RAG answer (LLM + context)
    3. Generate non-RAG answer (LLM alone)
    4. Return everything for comparison
    """
    try:
        # Step 1 — Retrieve similar tickets
        retrieved = retriever.retrieve(request.question)

        # Step 2 — Generate RAG answer
        rag_result = generator.generate_rag_answer(
            question=request.question,
            retrieved_tickets=retrieved,
        )

        # Step 3 — Generate non-RAG answer
        non_rag_result = generator.generate_non_rag_answer(
            question=request.question,
        )

        # Step 4 — Build response
        response = QueryResponse(
            question=request.question,
            rag_answer=rag_result["answer"],
            non_rag_answer=non_rag_result["answer"],
            retrieved_tickets=[
                RetrievedTicket(
                    tweet_id=t["tweet_id"],
                    text=t["text"],
                    response=t["response"],
                    similarity_score=t["similarity_score"],
                )
                for t in retrieved
            ],
            rag_latency_ms=rag_result["latency_ms"],
            non_rag_latency_ms=non_rag_result["latency_ms"],
            rag_cost_usd=rag_result["cost_usd"],
            non_rag_cost_usd=non_rag_result["cost_usd"],
        )

        # Step 5 — Log everything
        log_query(
            logger=logger,
            query=request.question,
            retrieved_ids=[t["tweet_id"] for t in retrieved],
            similarity_scores=[t["similarity_score"] for t in retrieved],
            rag_answer=rag_result["answer"],
            non_rag_answer=non_rag_result["answer"],
            rag_latency_ms=rag_result["latency_ms"],
            non_rag_latency_ms=non_rag_result["latency_ms"],
            rag_cost_usd=rag_result["cost_usd"],
            non_rag_cost_usd=non_rag_result["cost_usd"],
        )

        return response

    except Exception as e:
        log_error(logger, event="query", error=str(e))
        raise