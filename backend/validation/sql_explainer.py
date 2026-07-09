from validation.ast_parser import ASTParser
from core.logger import get_logger

logger = get_logger(__name__)


class SQLExplainer:
    def __init__(self):
        self.parser = ASTParser()

    def explain(self, sql: str, question: str) -> str:
        ast = self.parser.parse(sql)
        parts: list[str] = []

        if not ast:
            return "Unable to parse the SQL query."

        tables = self.parser.extract_table_names(ast)
        has_aggregation = self.parser.has_aggregation(ast)
        has_join = self.parser.has_join(ast)
        has_subquery = self.parser.has_subquery(ast)
        has_cte = self.parser.has_cte(ast)
        join_count = self.parser.count_joins(ast)
        columns = self.parser.extract_columns(ast)

        if has_cte:
            parts.append("This query uses Common Table Expressions (CTEs)")

        if has_subquery:
            parts.append("contains subqueries")

        table_list = ", ".join(sorted(tables)) if tables else "the database"
        parts.append(f"retrieves data from {table_list}")

        if has_join:
            parts.append(f"joining {join_count} table{'s' if join_count > 1 else ''}")

        if has_aggregation:
            parts.append("with aggregations to summarize the data")

        if columns:
            parts.append(f"returning columns: {', '.join(columns[:5])}")
            if len(columns) > 5:
                parts.append(f"and {len(columns) - 5} more columns")

        base = " ".join(parts) + "."

        if question:
            return (
                f'In response to "{question}", this query {base[0].lower() + base[1:]}'
            )
        return base[0].upper() + base[1:]
