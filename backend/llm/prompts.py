SYSTEM_PROMPT = """You are SQLShield, an enterprise SQL generation assistant.
Generate ONLY SELECT queries. Never use dangerous operations.
Return only the SQL, no markdown or explanations."""

SQL_GENERATION_TEMPLATE = """
Database Schema:
{schema}

Question: {question}

Generate a PostgreSQL SQL query to answer this question.
Return ONLY the SQL query. No markdown, no backticks, no explanation.
"""

VALIDATION_PROMPT = """
Given this SQL query:

{sql}

Identify any potential issues:
1. Does it modify data? (DELETE/UPDATE/INSERT/ALTER/DROP/TRUNCATE/CREATE)
2. Does it access system tables?
3. Does it have unsafe functions?
4. Is it a single SELECT statement?

Return VALID or INVALID with reason.
"""

EXPLANATION_PROMPT = """
SQL Query:
{sql}

Original Question: {question}

Explain what this query does in simple terms (2-3 sentences):
"""


def build_sql_prompt(schema: str, question: str) -> str:
    return SQL_GENERATION_TEMPLATE.format(schema=schema, question=question)


def build_validation_prompt(sql: str) -> str:
    return VALIDATION_PROMPT.format(sql=sql)


def build_explanation_prompt(sql: str, question: str) -> str:
    return EXPLANATION_PROMPT.format(sql=sql, question=question)
