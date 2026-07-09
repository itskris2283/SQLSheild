from pydantic import BaseModel, Field
from typing import Any, Optional
from datetime import datetime


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)


class ValidateRequest(BaseModel):
    sql: str = Field(..., min_length=1)


class ExplainRequest(BaseModel):
    sql: str = Field(..., min_length=1)
    question: str = Field(default="")


class QueryResult(BaseModel):
    sql: str
    safe: bool
    risk_level: str
    cost: dict
    explanation: str
    guardrail_details: dict
    results: dict
    execution_time: float


class ValidateResult(BaseModel):
    sql: str
    valid: bool
    message: str
    risk_level: str
    guardrail_details: dict
    cost: dict


class ExplainResult(BaseModel):
    sql: str
    explanation: str
    question: str


class HistoryItem(BaseModel):
    id: int
    question: str
    sql_query: str
    execution_time: Optional[float]
    cost: Optional[str]
    result_count: Optional[int]
    safe: Optional[bool]
    risk_level: Optional[str]
    explanation: Optional[str]
    error: Optional[str]
    created_at: Optional[datetime]


class SecurityLogItem(BaseModel):
    id: int
    question: str
    sql_query: str
    reason: str
    risk_level: str
    created_at: Optional[datetime]


class AnalyticsOverview(BaseModel):
    total_queries: int
    avg_execution_time: float
    blocked_queries: int
    failed_queries: int


class SchemaInfo(BaseModel):
    table_name: str
    columns: list[dict]
    row_count: int
    size: Optional[str]


class HealthResponse(BaseModel):
    status: str
    version: str
    database: str
    llm: str
