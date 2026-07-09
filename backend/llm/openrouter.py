import httpx
from typing import Optional
from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)


class OpenRouterClient:
    def __init__(self):
        self.api_key = settings.openrouter_api_key
        self.base_url = settings.openrouter_base_url
        self.model = settings.llm_model
        self.fallback_model = settings.llm_fallback_model
        self.http_client = httpx.AsyncClient(
            timeout=60.0,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )

    async def chat(self, messages: list[dict], model: Optional[str] = None) -> str:
        model = model or self.model
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.1,
            "max_tokens": 1024,
        }
        try:
            response = await self.http_client.post(
                f"{self.base_url}/chat/completions",
                json=payload,
            )
            if response.status_code == 429 and model != self.fallback_model:
                logger.warning(
                    f"Rate limited on {model}, falling back to {self.fallback_model}"
                )
                return await self.chat(messages, model=self.fallback_model)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"OpenRouter request failed: {e}")
            if model != self.fallback_model:
                logger.info(f"Falling back to {self.fallback_model}")
                return await self.chat(messages, model=self.fallback_model)
            raise

    async def generate_sql(self, prompt: str) -> str:
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a SQL generation assistant. Generate ONLY valid PostgreSQL SQL queries. "
                    "Return only the SQL query without markdown formatting, explanations, or backticks. "
                    "Never use DELETE, UPDATE, INSERT, ALTER, DROP, TRUNCATE, CREATE, GRANT, or REVOKE. "
                    "Use SELECT statements only."
                ),
            },
            {"role": "user", "content": prompt},
        ]
        return await self.chat(messages)

    async def generate_explanation(self, sql: str, question: str) -> str:
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a SQL explainer. Given a SQL query and the original question, "
                    "explain in simple natural language what this query does. "
                    "Be concise (2-3 sentences). Focus on what data is being retrieved and any filters or aggregations."
                ),
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nSQL: {sql}\n\nExplain this query:",
            },
        ]
        return await self.chat(messages)

    async def close(self) -> None:
        await self.http_client.aclose()


openrouter_client = OpenRouterClient()
