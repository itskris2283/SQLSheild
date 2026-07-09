from datetime import datetime
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import get_logger

logger = get_logger(__name__)


class SecurityLogs:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def log_attempt(
        self,
        question: str,
        attempted_sql: str,
        reason: str,
        risk_level: str = "BLOCKED",
    ) -> int:
        query = text("""
            INSERT INTO security_logs (question, sql_query, reason, risk_level, created_at)
            VALUES (:question, :sql, :reason, :risk_level, :now)
        """)
        await self.session.execute(
            query,
            {
                "question": question,
                "sql": attempted_sql,
                "reason": reason,
                "risk_level": risk_level,
                "now": datetime.utcnow().isoformat(),
            },
        )
        await self.session.commit()
        result = await self.session.execute(text("SELECT last_insert_rowid() AS id"))
        row = result.mappings().first()
        return row["id"] if row else 0

    async def get_recent_threats(self, limit: int = 50) -> list[dict]:
        query = text("""
            SELECT id, question, sql_query, reason, risk_level, created_at
            FROM security_logs
            WHERE risk_level = 'BLOCKED'
            ORDER BY created_at DESC
            LIMIT :limit
        """)
        result = await self.session.execute(query, {"limit": limit})
        return [dict(row) for row in result.mappings().all()]

    async def get_threat_summary(self) -> dict:
        query = text("""
            SELECT
                COUNT(*) as total_threats,
                COUNT(DISTINCT reason) as unique_threat_types,
                COUNT(DISTINCT SUBSTR(question, 1, 100)) as unique_attempts
            FROM security_logs
            WHERE risk_level = 'BLOCKED'
        """)
        result = await self.session.execute(query)
        return dict(result.mappings().first() or {})

    async def get_threats_by_type(self) -> list[dict]:
        query = text("""
            SELECT reason, COUNT(*) as count
            FROM security_logs
            WHERE risk_level = 'BLOCKED'
            GROUP BY reason
            ORDER BY count DESC
        """)
        result = await self.session.execute(query)
        return [dict(row) for row in result.mappings().all()]
