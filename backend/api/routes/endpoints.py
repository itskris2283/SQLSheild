import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from api.schemas.schemas import (
    QueryRequest,
    QueryResult,
    ValidateRequest,
    ValidateResult,
    ExplainRequest,
    ExplainResult,
    HistoryItem,
    SecurityLogItem,
    SchemaInfo,
    HealthResponse,
)
from api.dependencies.deps import (
    get_session,
    get_sql_generator,
    get_query_validator,
    get_guardrails,
    get_cost_estimator,
    get_sql_explainer,
    get_query_executor,
    get_result_formatter,
    get_history_repo,
    get_security_repo,
)
from database.schema_loader import SchemaLoader
from database.repositories.history_repo import QueryHistoryRepository
from database.repositories.security_repo import SecurityLogRepository
from database.repositories.analytics_repo import AnalyticsRepository
from llm.openrouter import openrouter_client
from llm.sql_generator import SQLGenerator
from validation.query_validator import QueryValidator
from validation.guardrails import Guardrails
from validation.cost_estimator import CostEstimator
from validation.sql_explainer import SQLExplainer
from execution.executor import QueryExecutor
from execution.result_formatter import ResultFormatter
from analytics.query_stats import QueryStats
from analytics.security_logs import SecurityLogs
from analytics.metrics import Metrics, timed
from core.logger import get_logger
from core.config import settings

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1", tags=["api"])


@router.post("/query", response_model=QueryResult)
@timed("query_endpoint")
async def execute_query(
    req: QueryRequest,
    session: AsyncSession = Depends(get_session),
):
    start = time.perf_counter()
    sql_generator = await get_sql_generator(session)
    validator = get_query_validator()
    guardrails = get_guardrails()
    cost_estimator = get_cost_estimator()
    explainer = get_sql_explainer()
    executor = await get_query_executor(session)
    formatter = get_result_formatter()
    history_repo = await get_history_repo(session)
    security_repo = await get_security_repo(session)

    sql, is_safe, risk_level, message = await sql_generator.generate(req.question)

    guardrail_details = guardrails.check(sql)
    cost = cost_estimator.estimate(sql)

    if not is_safe:
        if sql:
            await security_repo.log_blocked_query(req.question, sql, message)
        Metrics.increment("queries_blocked")
        elapsed = time.perf_counter() - start
        return QueryResult(
            sql=sql,
            safe=False,
            risk_level="BLOCKED",
            cost=cost,
            explanation=message,
            guardrail_details=guardrail_details,
            results={"columns": [], "rows": [], "row_count": 0, "error": message},
            execution_time=elapsed,
        )

    execution_result = await executor.execute(sql)
    formatted = formatter.format(execution_result)

    explanation = explainer.explain(sql, req.question)

    elapsed = time.perf_counter() - start
    Metrics.increment("queries_executed")

    await history_repo.save(
        question=req.question,
        sql=sql,
        execution_time=elapsed,
        cost=cost["cost_level"],
        result_count=formatted["row_count"],
        safe=True,
        risk_level=risk_level,
        explanation=explanation,
    )

    return QueryResult(
        sql=sql,
        safe=True,
        risk_level=risk_level,
        cost=cost,
        explanation=explanation,
        guardrail_details=guardrail_details,
        results=formatted,
        execution_time=elapsed,
    )


@router.post("/validate", response_model=ValidateResult)
@timed("validate_endpoint")
async def validate_query(
    req: ValidateRequest,
):
    validator = get_query_validator()
    guardrails = get_guardrails()
    cost_estimator = get_cost_estimator()

    is_valid, message = validator.validate(req.sql)
    guardrail_details = guardrails.check(req.sql)
    cost = cost_estimator.estimate(req.sql)

    risk_level = "SAFE" if is_valid else "BLOCKED"

    return ValidateResult(
        sql=req.sql,
        valid=is_valid,
        message=message,
        risk_level=risk_level,
        guardrail_details=guardrail_details,
        cost=cost,
    )


@router.post("/explain", response_model=ExplainResult)
@timed("explain_endpoint")
async def explain_query(
    req: ExplainRequest,
):
    explainer = get_sql_explainer()
    explanation = explainer.explain(req.sql, req.question)
    return ExplainResult(
        sql=req.sql,
        explanation=explanation,
        question=req.question,
    )


@router.get("/history")
async def get_history(
    limit: int = 100,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    repo = await get_history_repo(session)
    items = await repo.get_all(limit=limit, offset=offset)
    total = await repo.count()
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/analytics")
async def get_analytics(
    session: AsyncSession = Depends(get_session),
):
    stats = QueryStats(session)
    overview = await stats.get_overview()
    top_tables = await stats.get_top_tables()
    daily = await stats.get_daily_activity()
    costs = await stats.get_cost_summary()
    metrics_data = Metrics.get_all()
    return {
        "overview": overview,
        "top_tables": top_tables,
        "daily_activity": daily,
        "cost_distribution": costs,
        "metrics": metrics_data,
    }


@router.get("/security")
async def get_security_logs(
    limit: int = 100,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    repo = await get_security_repo(session)
    logs = await repo.get_logs(limit=limit, offset=offset)
    logs_obj = SecurityLogs(session)
    summary = await logs_obj.get_threat_summary()
    by_type = await logs_obj.get_threats_by_type()
    return {"logs": logs, "summary": summary, "threats_by_type": by_type}


@router.get("/schema")
async def get_schema(
    session: AsyncSession = Depends(get_session),
):
    loader = SchemaLoader(session)
    schema = await loader.load_schema()
    return {"schema": schema}


@router.get("/health", response_model=HealthResponse)
async def health_check(
    session: AsyncSession = Depends(get_session),
):
    db_status = "connected"
    llm_status = "configured" if settings.openrouter_api_key else "not configured"
    try:
        from sqlalchemy import text

        await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        database=db_status,
        llm=llm_status,
    )
