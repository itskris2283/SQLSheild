from typing import Any
from core.logger import get_logger

logger = get_logger(__name__)


class ResultFormatter:
    @staticmethod
    def format(results: dict) -> dict:
        if not results.get("success"):
            return {
                "columns": [],
                "rows": [],
                "row_count": 0,
                "total_available": 0,
                "error": results.get("error"),
            }

        columns = results.get("columns", [])
        rows = results.get("rows", [])

        formatted_rows: list[dict[str, Any]] = []
        for row in rows:
            formatted_rows.append(dict(zip(columns, row)))

        return {
            "columns": columns,
            "rows": formatted_rows,
            "row_count": results.get("row_count", 0),
            "total_available": results.get("total_available", 0),
            "error": None,
        }

    @staticmethod
    def to_csv(results: dict) -> str:
        columns = results.get("columns", [])
        rows = results.get("rows", [])

        csv_lines: list[str] = []
        csv_lines.append(",".join(columns))

        for row in rows:
            values: list[str] = []
            for cell in row:
                cell_str = str(cell) if cell is not None else ""
                if "," in cell_str or '"' in cell_str:
                    escaped = cell_str.replace('"', '""')
                    cell_str = f'"{escaped}"'
                values.append(cell_str)
            csv_lines.append(",".join(values))

        return "\n".join(csv_lines)
