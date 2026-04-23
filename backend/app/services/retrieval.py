
# RETRIEVAL.PY — CHROMADB EMBEDDING STORAGE AND SEARCH


import pandas as pd
from pathlib import Path
from sentence_transformers import SentenceTransformer
import chromadb
from app.core.config import get_settings


class TicketRetriever:
    """
    Manages the vector store: loads tickets, generates embeddings,
    stores them in ChromaDB, and retrieves similar tickets for a query.
    """

    def __init__(self):
        settings = get_settings()

        # Load embedding model
        self.embedding_model = SentenceTransformer(settings.embedding_model)

        # Initialize ChromaDB persistent client
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir
        )

        # Get or create the collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="support_tickets",
            metadata={"hnsw:space": "cosine"}
        )

        self.top_k = settings.retrieval_top_k

        # If collection is empty, build it from CSV
        if self.collection.count() == 0:
            self._build_index()

    def _build_index(self):
        """
        Load processed_tickets.csv, generate embeddings,
        and store everything in ChromaDB.
        Called once — subsequent runs reuse the persisted data.
        """
        settings = get_settings()
        data_path = Path(__file__).resolve().parents[2] / "data" / "processed_tickets.csv"

        if not data_path.exists():
            raise FileNotFoundError(f"Ticket data not found at {data_path}")

        print(f"Loading tickets from {data_path}...")
        df = pd.read_csv(data_path)
        print(f"Loaded {len(df):,} tickets")

        df["text_for_embedding"] = df["text_for_embedding"].fillna("").astype(str)

        print(f"After cleaning: {len(df):,} tickets")

        # Process in batches to manage memory
        batch_size = 5000
        total = len(df)

        for start in range(0, total, batch_size):
            end = min(start + batch_size, total)
            batch = df.iloc[start:end]

            texts = batch["text_for_embedding"].tolist()
            ids = [str(tid) for tid in batch["tweet_id"].tolist()]

            # Generate embeddings for this batch
            embeddings = self.embedding_model.encode(
                texts,
                show_progress_bar=False,
                batch_size=256
            ).tolist()

            # Store metadata alongside each embedding
            metadatas = []
            for _, row in batch.iterrows():
                metadatas.append({
                    "text_clean":     str(row["text_clean"]),
                    "response_clean": str(row["response_clean"]),
                    "priority":       int(row["priority"]),
                })

            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
            )

            progress = min(end, total)
            print(f"  Indexed {progress:,}/{total:,} ({progress/total*100:.1f}%)")

        print(f"✓ ChromaDB index built: {self.collection.count():,} tickets")

    def retrieve(self, query: str) -> list[dict]:
        """
        Find the top-k most similar tickets to the query.

        Args:
            query: The user's support question.

        Returns:
            List of dicts, each with: tweet_id, text, response,
            similarity_score.
        """
        # Embed the query using the same model
        query_embedding = self.embedding_model.encode(query).tolist()

        # Search ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=self.top_k,
        )

        # Format results
        tickets = []
        for i in range(len(results["ids"][0])):
            score = 1 - results["distances"][0][i]  # cosine distance → similarity
            tickets.append({
                "tweet_id":         results["ids"][0][i],
                "text":             results["metadatas"][0][i]["text_clean"],
                "response":         results["metadatas"][0][i]["response_clean"],
                "similarity_score": round(score, 4),
            })

        return tickets