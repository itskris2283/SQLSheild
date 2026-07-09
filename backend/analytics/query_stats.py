from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import get_logger

logger = get_logger(__name__)


class QueryStats:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_overview(self) -> dict:
        query = text("""
            SELECT
                COALESCE(COUNT(*), 0) as total_queries,
                COALESCE(AVG(execution_time), 0) as avg_execution_time,
                COALESCE(SUM(CASE WHEN safe = 0 THEN 1 ELSE 0 END), 0) as blocked_queries,
                COALESCE(SUM(CASE WHEN error IS NOT NULL THEN 1 ELSE 0 END), 0) as failed_queries
            FROM query_history
        """)
        result = await self.session.execute(query)
        return dict(result.mappings().first() or {})

    async def get_top_tables(self, limit: int = 10) -> list[dict]:
        query = text("""
            SELECT tables.table_name, COUNT(*) AS query_count
            FROM (
                SELECT name AS table_name
                FROM sqlite_master
                WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ) tables
            CROSS JOIN (
                SELECT sql_query FROM query_history WHERE sql_query IS NOT NULL
            ) q
            WHERE q.sql_query LIKE '%' || tables.table_name || '%'
            GROUP BY tables.table_name
            ORDER BY query_count DESC
            LIMIT :limit
        """)
        result = await self.session.execute(query, {"limit": limit})
        return [dict(row) for row in result.mappings().all()]

    async def get_daily_activity(self, days: int = 30) -> list[dict]:
        query = text("""
            SELECT
                DATE(created_at) as date,
                COUNT(*) as query_count,
                AVG(execution_time) as avg_time
            FROM query_history
            WHERE created_at >= datetime('now', '-' || :days || ' days')
            GROUP BY DATE(created_at)
            ORDER BY date
        """)
        result = await self.session.execute(query, {"days": days})
        return [dict(row) for row in result.mappings().all()]

    async def get_cost_summary(self) -> list[dict]:
        query = text("""
            SELECT cost, COUNT(*) as count
            FROM query_history
            GROUP BY cost
            ORDER BY count DESC
        """)
        result = await self.session.execute(query)
        return [dict(row) for row in result.mappings().all()]
