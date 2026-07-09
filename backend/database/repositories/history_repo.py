from datetime import datetime
from typing import Optional
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import get_logger

logger = get_logger(__name__)


class QueryHistoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(
        self,
        question: str,
        sql: str,
        execution_time: float,
        cost: str,
        result_count: int,
        safe: bool,
        risk_level: str,
        explanation: Optional[str] = None,
        error: Optional[str] = None,
    ) -> int:
        query = text("""
            INSERT INTO query_history
                (question, sql_query, execution_time, cost, result_count, safe, risk_level, explanation, error, created_at)
            VALUES
                (:question, :sql_query, :execution_time, :cost, :result_count, :safe, :risk_level, :explanation, :error, :created_at)
        """)
        await self.session.execute(
            query,
            {
                "question": question,
                "sql_query": sql,
                "execution_time": execution_time,
                "cost": cost,
                "result_count": result_count,
                "safe": 1 if safe else 0,
                "risk_level": risk_level,
                "explanation": explanation,
                "error": error,
                "created_at": datetime.utcnow().isoformat(),
            },
        )
        await self.session.commit()
        result = await self.session.execute(text("SELECT last_insert_rowid() AS id"))
        row = result.mappings().first()
        return row["id"] if row else 0

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[dict]:
        query = text("""
            SELECT id, question, sql_query, execution_time, cost, result_count,
                   safe, risk_level, explanation, error, created_at
            FROM query_history
            ORDER BY created_at DESC
            LIMIT :limit OFFSET :offset
        """)
        result = await self.session.execute(query, {"limit": limit, "offset": offset})
        rows = result.mappings().all()
        return [dict(row) for row in rows]

    async def count(self) -> int:
        query = text("SELECT COUNT(*) FROM query_history")
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def get_stats(self) -> dict:
        query = text("""
            SELECT
                COUNT(*) as total_queries,
                AVG(execution_time) as avg_time,
                SUM(CASE WHEN safe = 0 THEN 1 ELSE 0 END) as blocked_queries,
                SUM(CASE WHEN error IS NOT NULL THEN 1 ELSE 0 END) as failed_queries,
                COUNT(DISTINCT question) as unique_questions
            FROM query_history
        """)
        result = await self.session.execute(query)
        row = result.mappings().first()
        return dict(row) if row else {}
