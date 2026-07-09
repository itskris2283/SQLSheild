from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.logger import get_logger

logger = get_logger(__name__)


class SchemaLoader:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def load_schema(self) -> list[dict]:
        schema_info: list[dict] = []
        tables = await self._get_tables()
        for table in tables:
            table_name = table["table_name"]
            columns = await self._get_columns(table_name)
            schema_info.append(
                {
                    "table_name": table_name,
                    "columns": columns,
                    "row_count": await self._get_row_count(table_name),
                }
            )
        return schema_info

    async def _get_tables(self) -> list[dict]:
        query = text("""
            SELECT name AS table_name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        result = await self.session.execute(query)
        rows = result.mappings().all()
        return [
            {
                "table_name": row["table_name"],
                "table_schema": "main",
                "size": "N/A",
            }
            for row in rows
        ]

    async def _get_columns(self, table_name: str) -> list[dict]:
        query = text(f'PRAGMA table_info("{table_name}")')
        result = await self.session.execute(query)
        rows = result.mappings().all()
        return [
            {
                "name": row["name"],
                "type": row["type"] or "TEXT",
                "nullable": not row["notnull"],
                "default": row["dflt_value"],
                "is_primary_key": bool(row["pk"]),
            }
            for row in rows
        ]

    async def _get_row_count(self, table_name: str) -> int:
        query = text(f'SELECT COUNT(*) AS cnt FROM "{table_name}"')
        result = await self.session.execute(query)
        row = result.mappings().first()
        return row["cnt"] if row else 0

    async def get_schema_summary(self) -> str:
        schema = await self.load_schema()
        lines: list[str] = ["Database Schema:", ""]
        for table in schema:
            lines.append(f"Table: {table['table_name']} (~{table['row_count']} rows)")
            for col in table["columns"]:
                pk = "PK" if col["is_primary_key"] else "  "
                nullable = "NULL" if col["nullable"] else "NOT NULL"
                lines.append(f"  {pk} {col['name']}: {col['type']} ({nullable})")
            lines.append("")
        return "\n".join(lines)
