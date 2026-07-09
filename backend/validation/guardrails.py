import re
from validation.ast_parser import ASTParser
from core.constants import (
    DANGEROUS_KEYWORDS,
    DANGEROUS_FUNCTIONS,
    SYSTEM_SCHEMAS,
    ALLOWED_STATEMENT_TYPES,
)
from core.logger import get_logger

logger = get_logger(__name__)


class Guardrails:
    def __init__(self):
        self.parser = ASTParser()

    def check(self, sql: str) -> dict:
        sql_upper = sql.strip().upper()
        issues: list[str] = []

        for keyword in DANGEROUS_KEYWORDS:
            pattern = r"\b" + re.escape(keyword) + r"\b"
            if re.search(pattern, sql_upper):
                return {
                    "safe": False,
                    "risk_level": "BLOCKED",
                    "reason": f"Operation '{keyword}' is forbidden. Only SELECT queries are allowed.",
                    "issues": [f"Contains forbidden keyword: {keyword}"],
                }

        for func in DANGEROUS_FUNCTIONS:
            pattern = r"\b" + re.escape(func) + r"\s*\("
            if re.search(pattern, sql.lower()):
                return {
                    "safe": False,
                    "risk_level": "BLOCKED",
                    "reason": f"Function '{func}()' is dangerous and forbidden.",
                    "issues": [f"Contains dangerous function: {func}"],
                }

        ast = self.parser.parse(sql)

        if not ast:
            return {
                "safe": False,
                "risk_level": "BLOCKED",
                "reason": "Empty or invalid SQL.",
                "issues": ["No valid statement found."],
            }

        stmt_types = self.parser.get_statement_types(ast)
        for stmt in stmt_types:
            if stmt not in ALLOWED_STATEMENT_TYPES:
                return {
                    "safe": False,
                    "risk_level": "BLOCKED",
                    "reason": f"Statement type '{stmt}' is forbidden.",
                    "issues": [f"Unsupported statement type: {stmt}"],
                }

        tables = self.parser.extract_table_names(ast)
        for table in tables:
            if any(sys_schema in table.lower() for sys_schema in SYSTEM_SCHEMAS):
                return {
                    "safe": False,
                    "risk_level": "BLOCKED",
                    "reason": f"Access to system schema '{table}' is blocked.",
                    "issues": [f"System table access: {table}"],
                }

        if len(ast) > 1:
            return {
                "safe": False,
                "risk_level": "BLOCKED",
                "reason": "Multiple statements are not allowed.",
                "issues": [f"Found {len(ast)} statements, expected 1."],
            }

        return {
            "safe": True,
            "risk_level": "SAFE",
            "reason": "Query passed all guardrails.",
            "issues": [],
        }
