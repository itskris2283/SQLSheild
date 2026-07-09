from validation.ast_parser import ASTParser
from core.constants import (
    ALLOWED_STATEMENT_TYPES,
    DANGEROUS_KEYWORDS,
    SYSTEM_SCHEMAS,
    DANGEROUS_FUNCTIONS,
)
from core.logger import get_logger

logger = get_logger(__name__)


class QueryValidator:
    def __init__(self):
        self.parser = ASTParser()

    def validate(self, sql: str) -> tuple[bool, str]:
        sql_upper = sql.strip().upper()

        for keyword in DANGEROUS_KEYWORDS:
            if keyword in sql_upper:
                return False, f"Dangerous keyword '{keyword}' detected."

        ast = self.parser.parse(sql)

        if not ast:
            return False, "Empty or invalid SQL."

        stmt_types = self.parser.get_statement_types(ast)
        for stmt in stmt_types:
            if stmt not in ALLOWED_STATEMENT_TYPES:
                return False, f"Statement type '{stmt}' is not allowed."

        tables = self.parser.extract_table_names(ast)
        for table in tables:
            if any(sys_schema in table.lower() for sys_schema in SYSTEM_SCHEMAS):
                return False, f"Access to system table '{table}' is forbidden."

        functions = self.parser.extract_functions(ast)
        for func_sql in functions:
            func_upper = func_sql.upper().rstrip("()")
            if func_upper in DANGEROUS_FUNCTIONS:
                return False, f"Dangerous function '{func_sql}' detected."

        if len(ast) > 1:
            return False, "Multiple statements are not allowed."

        return True, "Query is valid."

    def classify_query(self, sql: str) -> str:
        ast = self.parser.parse(sql)
        if self.parser.has_cte(ast if ast else []):
            return "COMPLEX"
        if self.parser.has_aggregation(ast if ast else []):
            return "AGGREGATE"
        if self.parser.has_join(ast if ast else []):
            return "JOIN"
        return "SIMPLE_SELECT"
