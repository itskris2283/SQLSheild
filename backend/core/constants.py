DANGEROUS_KEYWORDS: set[str] = {
    "DELETE",
    "UPDATE",
    "INSERT",
    "ALTER",
    "DROP",
    "TRUNCATE",
    "CREATE",
    "GRANT",
    "REVOKE",
    "EXEC",
    "EXECUTE",
}

DANGEROUS_FUNCTIONS: set[str] = {
    "pg_sleep",
    "sleep",
    "benchmark",
    "xp_cmdshell",
    "exec",
    "execute",
    "eval",
}

SYSTEM_SCHEMAS: set[str] = {
    "pg_catalog",
    "information_schema",
    "pg_toast",
    "mysql",
    "performance_schema",
    "sys",
}

ALLOWED_STATEMENT_TYPES: set[str] = {
    "SELECT",
    "WITH",
    "EXPLAIN",
}

COST_THRESHOLDS = {
    "LOW": 10000,
    "MEDIUM": 100000,
    "HIGH": 1000000,
    "CRITICAL": float("inf"),
}

QUERY_CATEGORIES = {
    "SIMPLE_SELECT": "A simple SELECT query without joins or aggregations.",
    "AGGREGATE": "A query with aggregation functions (SUM, COUNT, AVG, etc.).",
    "JOIN": "A query joining multiple tables.",
    "COMPLEX": "A query with subqueries, CTEs, or complex operations.",
}

RISK_LEVELS = {
    "SAFE": 0,
    "LOW_RISK": 1,
    "MEDIUM_RISK": 2,
    "HIGH_RISK": 3,
    "BLOCKED": 4,
}
