from core.logger import get_logger
from core.constants import SYSTEM_SCHEMAS, DANGEROUS_KEYWORDS
from llm.openrouter import openrouter_client
from llm.prompts import build_sql_prompt
from validation.query_validator import QueryValidator
from validation.guardrails import Guardrails
from database.schema_loader import SchemaLoader

logger = get_logger(__name__)


class SQLGenerator:
    def __init__(self, schema_loader: SchemaLoader):
        self.schema_loader = schema_loader
        self.validator = QueryValidator()
        self.guardrails = Guardrails()

    async def generate(self, question: str) -> tuple[str, bool, str, str]:
        schema_summary = await self.schema_loader.get_schema_summary()
        prompt = build_sql_prompt(schema_summary, question)

        try:
            sql = await openrouter_client.generate_sql(prompt)
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            return "", False, "BLOCKED", f"LLM service unavailable: {e}"
        sql = self._clean_sql(sql)

        is_valid, error_msg = self.validator.validate(sql)
        if not is_valid:
            logger.warning(f"Validation failed: {error_msg}")
            return sql, False, "BLOCKED", error_msg

        guardrail_result = self.guardrails.check(sql)
        if not guardrail_result["safe"]:
            logger.warning(f"Guardrail blocked: {guardrail_result['reason']}")
            return sql, False, "BLOCKED", guardrail_result["reason"]

        return sql, True, "SAFE", "Query passed all validation checks."

    def _clean_sql(self, sql: str) -> str:
        sql = sql.strip()
        if sql.startswith("```"):
            sql = sql.split("\n", 1)[-1] if "\n" in sql else sql[3:]
        if sql.endswith("```"):
            sql = sql.rsplit("```", 1)[0]
        sql = sql.strip()
        for prefix in ["sql", "SQL", "Sql"]:
            if sql.startswith(prefix):
                sql = sql[len(prefix) :].strip()
        return sql
