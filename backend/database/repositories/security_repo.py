from datetime import datetime
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import get_logger

logger = get_logger(__name__)


class SecurityLogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def log_blocked_query(
        self,
        question: str,
        sql: str,
        reason: str,
        risk_level: str = "BLOCKED",
    ) -> int:
        query = text("""
            INSERT INTO security_logs
                (question, sql_query, reason, risk_level, created_at)
            VALUES
                (:question, :sql_query, :reason, :risk_level, :created_at)
        """)
        await self.session.execute(
            query,
            {
                "question": question,
                "sql_query": sql,
                "reason": reason,
                "risk_level": risk_level,
                "created_at": datetime.utcnow().isoformat(),
            },
        )
        await self.session.commit()
        result = await self.session.execute(text("SELECT last_insert_rowid() AS id"))
        row = result.mappings().first()
        return row["id"] if row else 0

    async def get_logs(self, limit: int = 100, offset: int = 0) -> list[dict]:
        query = text("""
            SELECT id, question, sql_query, reason, risk_level, created_at
            FROM security_logs
            ORDER BY created_at DESC
            LIMIT :limit OFFSET :offset
        """)
        result = await self.session.execute(query, {"limit": limit, "offset": offset})
        rows = result.mappings().all()
        return [dict(row) for row in rows]

    async def get_stats(self) -> dict:
        query = text("""
            SELECT
                COUNT(*) as total_blocked,
                COUNT(DISTINCT reason) as unique_reasons,
                COUNT(DISTINCT question) as unique_questions
            FROM security_logs
        """)
        result = await self.session.execute(query)
        row = result.mappings().first()
        return dict(row) if row else {}
