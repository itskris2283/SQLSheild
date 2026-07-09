from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.config import settings
from core.logger import get_logger
from core.constants import DANGEROUS_KEYWORDS

logger = get_logger(__name__)


class QueryExecutor:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, sql: str, max_rows: int | None = None) -> dict:
        sql_upper = sql.strip().upper()
        for kw in DANGEROUS_KEYWORDS:
            if kw in sql_upper:
                return {
                    "success": False,
                    "error": f"Execution blocked: '{kw}' is not allowed.",
                    "columns": [],
                    "rows": [],
                    "row_count": 0,
                }

        max_rows = max_rows or settings.max_query_rows

        try:
            result = await self.session.execute(text(sql))

            if result.returns_rows:
                rows_data = result.mappings().all()
                columns = list(rows_data[0].keys()) if rows_data else []
                rows = [list(row.values()) for row in rows_data[:max_rows]]
                return {
                    "success": True,
                    "error": None,
                    "columns": columns,
                    "rows": rows,
                    "row_count": len(rows),
                    "total_available": len(rows_data),
                }
            else:
                return {
                    "success": True,
                    "error": None,
                    "columns": [],
                    "rows": [],
                    "row_count": 0,
                }

        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "columns": [],
                "rows": [],
                "row_count": 0,
            }
