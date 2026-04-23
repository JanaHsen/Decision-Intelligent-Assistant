
# GENERATION.PY — LLM CALLS (RAG + NON-RAG + ZERO-SHOT)


import time
from anthropic import Anthropic
from app.core.config import get_settings


class LLMGenerator:
    """
    Handles all Anthropic Claude API calls:
    - RAG answer generation (with retrieved context)
    - Non-RAG answer generation (no context)
    - Zero-shot priority prediction
    """

    def __init__(self):
        settings = get_settings()
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-5"

        # Pricing per million tokens (Claude Sonnet)
        self.input_price_per_million = 3.00
        self.output_price_per_million = 15.00
        print("API KEY:", settings.anthropic_api_key)

    def _calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate the USD cost of an API call."""
        input_cost = (input_tokens / 1_000_000) * self.input_price_per_million
        output_cost = (output_tokens / 1_000_000) * self.output_price_per_million
        return round(input_cost + output_cost, 6)

    def generate_rag_answer(self, question: str, retrieved_tickets: list[dict]) -> dict:
        """
        Generate an answer using retrieved tickets as context.

        Args:
            question: The user's support question.
            retrieved_tickets: List of dicts from retrieval.py,
                each with text, response, similarity_score.

        Returns:
            dict with keys: answer, latency_ms, cost_usd
        """
        # Build context from retrieved tickets
        context_parts = []
        for i, ticket in enumerate(retrieved_tickets, 1):
            context_parts.append(
                f"--- Past Ticket {i} (similarity: {ticket['similarity_score']:.2f}) ---\n"
                f"Customer: {ticket['text']}\n"
                f"Brand Response: {ticket['response']}"
            )
        context = "\n\n".join(context_parts)

        system_prompt = (
            "You are a customer support assistant. "
            "You will be given a customer's question and several similar past support tickets with their resolutions. "
            "Use the past tickets as reference to provide a helpful, specific answer. "
            "If the past tickets are relevant, reference the solutions that worked. "
            "If they are not relevant, say so and provide the best general advice you can. "
            "Be concise and practical. "
            "Respond in plain text only. Do NOT use Markdown formatting — no asterisks, no bold, no headers, no bullet points. Write as flowing sentences and paragraphs."
        )

        user_message = (
            f"Customer Question:\n{question}\n\n"
            f"Similar Past Tickets:\n{context}"
        )

        start = time.time()

        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}]
        )

        latency_ms = (time.time() - start) * 1000

        answer = response.content[0].text
        cost = self._calculate_cost(
            response.usage.input_tokens,
            response.usage.output_tokens
        )

        return {
            "answer":     answer,
            "latency_ms": round(latency_ms, 2),
            "cost_usd":   cost,
        }

    def generate_non_rag_answer(self, question: str) -> dict:
        """
        Generate an answer with no retrieved context.
        The LLM relies solely on its training data.

        Args:
            question: The user's support question.

        Returns:
            dict with keys: answer, latency_ms, cost_usd
        """
        system_prompt = (
    "You are a customer support assistant. "
    "Answer the customer's question as helpfully as you can. "
    "You have no access to past tickets or internal records. "
    "Be concise and practical. "
    "Respond in plain text only. Do NOT use Markdown formatting — no asterisks, no bold, no headers, no bullet points. Write as flowing sentences and paragraphs."
)

        start = time.time()

        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            system=system_prompt,
            messages=[{"role": "user", "content": question}]
        )

        latency_ms = (time.time() - start) * 1000

        answer = response.content[0].text
        cost = self._calculate_cost(
            response.usage.input_tokens,
            response.usage.output_tokens
        )

        return {
            "answer":     answer,
            "latency_ms": round(latency_ms, 2),
            "cost_usd":   cost,
        }

    def predict_priority_zero_shot(self, text: str) -> dict:
        """
        Ask the LLM to classify a tweet as urgent or normal
        with no training data — pure zero-shot prediction.

        Args:
            text: The tweet text to classify.

        Returns:
            dict with keys: prediction, confidence, latency_ms, cost_usd
        """
        system_prompt = (
            "You are a ticket triage system. "
            "Classify the following customer support tweet as either 'urgent' or 'normal'. "
            "Respond with ONLY a JSON object in this exact format, nothing else:\n"
            '{"prediction": "urgent" or "normal", "confidence": 0.0 to 1.0}\n'
            "Urgent means the customer needs immediate help: billing fraud, account hacked, "
            "service completely down, safety issue, legal threat, or extreme frustration. "
            "Normal means routine inquiry, general question, mild complaint, or feature request."
        )

        start = time.time()

        response = self.client.messages.create(
            model=self.model,
            max_tokens=50,
            system=system_prompt,
            messages=[{"role": "user", "content": text}]
        )

        latency_ms = (time.time() - start) * 1000

        cost = self._calculate_cost(
            response.usage.input_tokens,
            response.usage.output_tokens
        )

        # Parse the LLM's JSON response
        import json
        try:
            result = json.loads(response.content[0].text.strip())
            prediction = result.get("prediction", "normal").lower()
            confidence = float(result.get("confidence", 0.5))

            # Validate values
            if prediction not in ("urgent", "normal"):
                prediction = "normal"
            confidence = max(0.0, min(1.0, confidence))

        except (json.JSONDecodeError, ValueError, KeyError):
            # If LLM didn't return valid JSON, default to normal
            prediction = "normal"
            confidence = 0.5

        return {
            "prediction":  prediction,
            "confidence":  round(confidence, 4),
            "latency_ms":  round(latency_ms, 2),
            "cost_usd":    cost,
        }
