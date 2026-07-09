import sqlglot
from sqlglot import exp
from core.logger import get_logger

logger = get_logger(__name__)


class ASTParser:
    @staticmethod
    def parse(sql: str) -> list[exp.Expression]:
        try:
            parsed = sqlglot.parse(sql, dialect="postgres")
            return [p for p in parsed if p is not None]
        except Exception as e:
            logger.error(f"AST parsing failed: {e}")
            return []

    @staticmethod
    def extract_table_names(ast: list[exp.Expression]) -> set[str]:
        tables: set[str] = set()
        for statement in ast:
            for table in statement.find_all(exp.Table):
                parts = []
                if table.catalog:
                    parts.append(table.catalog)
                if table.db:
                    parts.append(table.db)
                if table.name:
                    parts.append(table.name)
                if parts:
                    tables.add(".".join(parts))
        return tables

    @staticmethod
    def extract_columns(ast: list[exp.Expression]) -> list[str]:
        columns: list[str] = []
        for statement in ast:
            for col in statement.find_all(exp.Column):
                if col.name:
                    columns.append(col.name)
        return columns

    @staticmethod
    def extract_functions(ast: list[exp.Expression]) -> list[str]:
        functions: list[str] = []
        for statement in ast:
            for func in statement.find_all(exp.Func):
                functions.append(func.sql())
        return functions

    @staticmethod
    def get_statement_types(ast: list[exp.Expression]) -> set[str]:
        types: set[str] = set()
        for statement in ast:
            types.add(statement.key.upper())
        return types

    @staticmethod
    def has_subquery(ast: list[exp.Expression]) -> bool:
        for statement in ast:
            for _ in statement.find_all(exp.Subquery):
                return True
        return False

    @staticmethod
    def has_join(ast: list[exp.Expression]) -> bool:
        for statement in ast:
            for _ in statement.find_all(exp.Join):
                return True
        return False

    @staticmethod
    def has_aggregation(ast: list[exp.Expression]) -> bool:
        agg_funcs = {exp.Sum, exp.Count, exp.Avg, exp.Max, exp.Min}
        for statement in ast:
            for func in statement.find_all(exp.Func):
                if type(func) in agg_funcs:
                    return True
        return False

    @staticmethod
    def has_cte(ast: list[exp.Expression]) -> bool:
        for statement in ast:
            withs = statement.args.get("with")
            if withs:
                return True
        return False

    @staticmethod
    def count_joins(ast: list[exp.Expression]) -> int:
        count = 0
        for statement in ast:
            for _ in statement.find_all(exp.Join):
                count += 1
        return count
