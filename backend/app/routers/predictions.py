
# PREDICTION.PY — ML AND LLM PRIORITY PREDICTION ENDPOINTS


from fastapi import APIRouter, Depends
from app.schemas.models import PredictionRequest, PredictionResponse, SinglePrediction
from app.services.classifier import PriorityClassifier
from app.services.generation import LLMGenerator
from app.utils.logger import setup_logger, log_prediction, log_error

router = APIRouter(prefix="/predict", tags=["Prediction"])


# DEPENDENCY SINGLETONS


_classifier = None
_generator = None
_logger = None


def get_classifier() -> PriorityClassifier:
    global _classifier
    if _classifier is None:
        _classifier = PriorityClassifier()
    return _classifier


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

@router.post("/", response_model=PredictionResponse)
async def predict_priority(
    request: PredictionRequest,
    classifier: PriorityClassifier = Depends(get_classifier),
    generator: LLMGenerator = Depends(get_generator),
    logger=Depends(get_logger),
):
    """
    Predict ticket priority using both methods:
    1. ML model (Random Forest + TF-IDF) — fast, free
    2. LLM zero-shot (Claude) — slower, costs money
    Return both for comparison.
    """
    try:
        # Step 1 — ML prediction
        ml_result = classifier.predict(request.text)

        # Step 2 — LLM zero-shot prediction
        llm_result = generator.predict_priority_zero_shot(request.text)

        # Step 3 — Build response
        response = PredictionResponse(
            text=request.text,
            ml=SinglePrediction(
                method="ml",
                prediction=ml_result["prediction"],
                confidence=ml_result["confidence"],
                latency_ms=ml_result["latency_ms"],
                cost_usd=ml_result["cost_usd"],
            ),
            llm=SinglePrediction(
                method="llm_zero_shot",
                prediction=llm_result["prediction"],
                confidence=llm_result["confidence"],
                latency_ms=llm_result["latency_ms"],
                cost_usd=llm_result["cost_usd"],
            ),
        )

        # Step 4 — Log everything
        log_prediction(
            logger=logger,
            text=request.text,
            ml_prediction=ml_result["prediction"],
            ml_confidence=ml_result["confidence"],
            ml_latency_ms=ml_result["latency_ms"],
            llm_prediction=llm_result["prediction"],
            llm_confidence=llm_result["confidence"],
            llm_latency_ms=llm_result["latency_ms"],
            llm_cost_usd=llm_result["cost_usd"],
        )

        return response

    except Exception as e:
        log_error(logger, event="prediction", error=str(e))
        raise