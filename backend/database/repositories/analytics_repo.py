from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import get_logger

logger = get_logger(__name__)


class AnalyticsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_most_queried_tables(self, limit: int = 10) -> list[dict]:
        query = text("""
            SELECT table_name, COUNT(*) as query_count
            FROM (
                SELECT sql_query FROM query_history WHERE sql_query IS NOT NULL
            )
            CROSS JOIN (
                SELECT name AS table_name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            )
            WHERE sql_query LIKE '%' || table_name || '%'
            GROUP BY table_name
            ORDER BY query_count DESC
            LIMIT :limit
        """)
        result = await self.session.execute(query, {"limit": limit})
        rows = result.mappings().all()
        return [dict(row) for row in rows]

    async def get_daily_query_stats(self, days: int = 30) -> list[dict]:
        query = text("""
            SELECT
                DATE(created_at) as date,
                COUNT(*) as total,
                AVG(execution_time) as avg_time,
                SUM(CASE WHEN safe = 0 THEN 1 ELSE 0 END) as blocked
            FROM query_history
            WHERE created_at >= datetime('now', '-' || :days || ' days')
            GROUP BY DATE(created_at)
            ORDER BY date
        """)
        result = await self.session.execute(query, {"days": days})
        rows = result.mappings().all()
        return [dict(row) for row in rows]

    async def get_cost_distribution(self) -> list[dict]:
        query = text("""
            SELECT cost, COUNT(*) as count
            FROM query_history
            GROUP BY cost
            ORDER BY count DESC
        """)
        result = await self.session.execute(query)
        rows = result.mappings().all()
        return [dict(row) for row in rows]

    async def get_risk_distribution(self) -> list[dict]:
        query = text("""
            SELECT risk_level, COUNT(*) as count
            FROM query_history
            GROUP BY risk_level
            ORDER BY count DESC
        """)
        result = await self.session.execute(query)
        rows = result.mappings().all()
        return [dict(row) for row in rows]
