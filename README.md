# Decision Intelligence Assistant

An AI-powered customer support system that combines retrieval augmented generation (RAG), a classical ML priority classifier, and an LLM zero-shot baseline into a single end-to-end comparison tool.

Built as a capstone project for the SE Factory AI Engineering bootcamp.

---

## What it does

Given a customer support question, the system:

1. Retrieves the 5 most semantically similar past tickets from a corpus of 1.14 million real customer support conversations.
2. Generates two answers in parallel — one grounded in retrieved context (RAG), one without any context (non-RAG) — to compare quality.
3. Predicts ticket priority (urgent vs normal) using two independent methods: a trained Random Forest + TF-IDF classifier, and Claude's zero-shot classification.
4. Returns all results side by side with latency and cost metrics for direct comparison.

The core purpose is pedagogical: to empirically compare RAG vs non-RAG answer quality, and small ML models vs LLMs on the same classification task.

---

## Architecture
┌─────────────────┐         ┌──────────────────┐
│  React Frontend │ ──────► │  FastAPI Backend │
│   (nginx:80)    │  /api   │    (port 8000)   │
└─────────────────┘         └────────┬─────────┘
│
┌───────────────┼────────────────┐
│               │                │
┌──────▼──────┐ ┌──────▼──────┐ ┌───────▼────────┐
│  ChromaDB   │ │ scikit-learn│ │  Anthropic API │
│ (1.1M vecs) │ │ RF + TF-IDF │ │    (Claude)    │
└─────────────┘ └─────────────┘ └────────────────┘
- **Frontend**: React + Vite, served through nginx reverse proxy
- **Backend**: FastAPI with Pydantic schemas, structured JSON logging
- **Vector Store**: ChromaDB (persistent mode) with sentence-transformers embeddings (`all-MiniLM-L6-v2`)
- **ML Model**: Random Forest classifier on TF-IDF features, trained on 1.44M tweets
- **LLM**: Anthropic Claude Sonnet 4.5 via official SDK
- **Orchestration**: Docker Compose with named volumes for ChromaDB persistence

---

## Project structure
Decision-Intelligent-Assistant/
├── backend/
│   ├── app/
│   │   ├── core/config.py          # Pydantic settings
│   │   ├── utils/logger.py         # Structured logging
│   │   ├── schemas/models.py       # Request/response models
│   │   ├── services/
│   │   │   ├── retrieval.py        # ChromaDB retrieval
│   │   │   ├── generation.py       # Claude API calls
│   │   │   └── classifier.py       # Sklearn model wrapper
│   │   ├── routers/
│   │   │   ├── query.py            # POST /query/
│   │   │   └── prediction.py       # POST /predict/
│   │   └── main.py                 # FastAPI app
│   ├── data/                       # Processed tickets CSV
│   ├── models/                     # Saved .joblib artifacts
│   ├── Dockerfile
│   └── pyproject.toml              # uv-managed dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── QueryPanel.jsx
│   │   │   ├── ResultsPanel.jsx
│   │   │   ├── AnswerComparison.jsx
│   │   │   ├── SourceTickets.jsx
│   │   │   └── PredictionComparison.jsx
│   │   ├── App.jsx
│   │   └── App.css
│   ├── Dockerfile                  # Multi-stage build (node → nginx)
│   ├── nginx.conf                  # Reverse proxy to backend
│   └── package.json
├── notebooks/                      # ML pipeline notebook
├── docker-compose.yml
└── .env                            # ANTHROPIC_API_KEY
---

## Running the project

### Prerequisites

- Docker Desktop installed and running
- An Anthropic API key

### Setup

1. Clone the repository:
```bash
   git clone https://github.com/<your-username>/Decision-Intelligent-Assistant.git
   cd Decision-Intelligent-Assistant
```

2. Generate the data and model artifacts by running the notebook in `notebooks/` 
   on the [Customer Support on Twitter dataset](https://www.kaggle.com/datasets/thoughtvector/customer-support-on-twitter).
   Place the outputs in `backend/data/` and `backend/models/`.

3. Create a `.env` file in the project root:

4. Build and start the full stack:
```bash
   docker compose up --build
```

5. Open `http://localhost:3000` in your browser.

**First-run note**: ChromaDB will build the vector index from 1.14M tickets on the first query. This takes 20-30 minutes. Subsequent runs reuse the persisted index and are instant.

---

## Key findings

### RAG vs non-RAG

On a real test query ("How do I get a refund for a cancelled flight?"), the RAG answer cited a specific phone number, booking-reference format, and airline-specific terminology ("credit shell") — all recovered from actual past tickets. The non-RAG answer gave generic advice that could apply to any airline.

**Takeaway**: RAG doesn't make the LLM smarter — it makes the LLM specific to your business.

### ML classifier vs LLM zero-shot

For priority classification, the trained Random Forest + TF-IDF model outperformed the LLM on speed, cost, and accuracy:

| Method | Latency | Cost | Example accuracy |
|--------|---------|------|------------------|
| RF + TF-IDF | ~166ms | $0.00 | 98% confident on urgent case |
| Claude zero-shot | ~1280ms | $0.0007 | 50% confidence (JSON parse fallback) |

**Takeaway**: For narrow classification tasks on domain-specific data, small specialized models beat general LLMs. Use the right tool for the job.

---

## Design decisions

- **CPU-only PyTorch**: The backend uses `torch+cpu` via a custom `uv` index, reducing Docker image size from ~5GB to ~1.5GB. No GPU required for inference at this scale.
- **Lazy ChromaDB initialization**: The retriever initializes on first request rather than at startup, keeping the server responsive during the long initial indexing.
- **nginx reverse proxy**: The frontend calls `/api/...` instead of a hardcoded backend URL, avoiding CORS issues and enabling clean deployment.
- **Two independent predictions**: ML and LLM predictions run as separate endpoints to keep failure modes isolated — if one fails, the other still returns.
- **Named Docker volumes**: ChromaDB and logs persist across container restarts.

---

## Known limitations

- **First-run indexing time**: 20-30 minutes for 1.14M rows on CPU. A production version would pre-build the index during image build or in a separate init job.
- **Memory footprint**: Serving 1.14M vectors requires several GB of RAM, making most free-tier cloud hosts unsuitable.
- **No authentication**: The API is open. Any deployment to the public internet needs an auth layer.
- **LLM JSON parsing fragility**: The zero-shot classifier falls back to 50% confidence when Claude returns malformed JSON. A production version would use structured outputs or tool use.
- **Single-language support**: Everything assumes English input and output.

---

## Tech stack

**Backend**: Python 3.13, FastAPI, uvicorn, Pydantic, sentence-transformers, ChromaDB, scikit-learn, pandas, Anthropic SDK  
**Frontend**: React 19, Vite, axios  
**Infrastructure**: Docker, Docker Compose, nginx  
**Data**: [Customer Support on Twitter dataset](https://www.kaggle.com/datasets/thoughtvector/customer-support-on-twitter) (2.8M rows, cleaned to 1.14M usable pairs)

---
