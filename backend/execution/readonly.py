from core.constants import DANGEROUS_KEYWORDS
from core.logger import get_logger

logger = get_logger(__name__)


class ReadOnlyChecker:
    @staticmethod
    def check(sql: str) -> dict:
        sql_upper = sql.strip().upper()

        for keyword in DANGEROUS_KEYWORDS:
            if keyword in sql_upper:
                return {
                    "readonly": False,
                    "reason": f"Query contains '{keyword}' which is a write/destructive operation.",
                }

        return {
            "readonly": True,
            "reason": "Query is read-only.",
        }

    @staticmethod
    def ensure_readonly(sql: str) -> str | None:
        result = ReadOnlyChecker.check(sql)
        if not result["readonly"]:
            return result["reason"]
        return None
