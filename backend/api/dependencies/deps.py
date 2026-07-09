from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from database.postgres import async_session_factory, get_db_session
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


get_session = get_db_session


async def get_schema_loader(session: AsyncSession = None) -> SchemaLoader:
    if session is None:
        async with async_session_factory() as sess:
            return SchemaLoader(sess)
    return SchemaLoader(session)


async def get_sql_generator(session: AsyncSession) -> SQLGenerator:
    loader = SchemaLoader(session)
    return SQLGenerator(loader)


def get_query_validator() -> QueryValidator:
    return QueryValidator()


def get_guardrails() -> Guardrails:
    return Guardrails()


def get_cost_estimator() -> CostEstimator:
    return CostEstimator()


def get_sql_explainer() -> SQLExplainer:
    return SQLExplainer()


async def get_query_executor(session: AsyncSession) -> QueryExecutor:
    return QueryExecutor(session)


def get_result_formatter() -> ResultFormatter:
    return ResultFormatter()


async def get_history_repo(session: AsyncSession) -> QueryHistoryRepository:
    return QueryHistoryRepository(session)


async def get_security_repo(session: AsyncSession) -> SecurityLogRepository:
    return SecurityLogRepository(session)


async def get_analytics_repo(session: AsyncSession) -> AnalyticsRepository:
    return AnalyticsRepository(session)
