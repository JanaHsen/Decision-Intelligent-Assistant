
# MAIN.PY — FASTAPI APPLICATION ENTRY POINT


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import query, predictions
from app.utils.logger import setup_logger


def create_app() -> FastAPI:
    """
    Build and configure the FastAPI application.
    """
    app = FastAPI(
        title="Decision Intelligence Assistant",
        description=(
            "A knowledge assistant that compares RAG vs non-RAG answers "
            "and ML vs LLM priority predictions on customer support tickets."
        ),
        version="1.0.0",
    )

    # --------------------------------------------------------
    # CORS — allow the React frontend to call the backend
    # --------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:3000", "http://frontend:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --------------------------------------------------------
    # ROUTERS
    # --------------------------------------------------------
    app.include_router(query.router)
    app.include_router(predictions.router)

    # --------------------------------------------------------
    # STARTUP EVENT
    # --------------------------------------------------------
    @app.on_event("startup")
    async def startup():
        logger = setup_logger()
        logger.info("Decision Intelligence Assistant starting up")

    # --------------------------------------------------------
    # HEALTH CHECK
    # --------------------------------------------------------
    @app.get("/health", tags=["Health"])
    async def health_check():
        return {"status": "ok"}

    return app


app = create_app()