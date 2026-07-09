from validation.ast_parser import ASTParser
from core.constants import COST_THRESHOLDS
from core.logger import get_logger

logger = get_logger(__name__)


class CostEstimator:
    def __init__(self):
        self.parser = ASTParser()

    def estimate(self, sql: str) -> dict:
        ast = self.parser.parse(sql)

        join_count = self.parser.count_joins(ast) if ast else 0
        has_aggregation = self.parser.has_aggregation(ast) if ast else False
        has_subquery = self.parser.has_subquery(ast) if ast else False
        has_cte = self.parser.has_cte(ast) if ast else False
        tables = self.parser.extract_table_names(ast) if ast else set()

        base_rows = 1000
        row_multiplier = 1.0

        if join_count > 0:
            row_multiplier *= (join_count + 1) * 2

        if has_aggregation:
            row_multiplier *= 1.5

        if has_subquery:
            row_multiplier *= 3

        if has_cte:
            row_multiplier *= 2

        estimated_rows = int(base_rows * row_multiplier)

        complexity_score = 0
        complexity_score += join_count * 10
        complexity_score += 15 if has_aggregation else 0
        complexity_score += 25 if has_subquery else 0
        complexity_score += 10 if has_cte else 0

        if estimated_rows <= COST_THRESHOLDS["LOW"]:
            cost_level = "LOW"
        elif estimated_rows <= COST_THRESHOLDS["MEDIUM"]:
            cost_level = "MEDIUM"
        elif estimated_rows <= COST_THRESHOLDS["HIGH"]:
            cost_level = "HIGH"
        else:
            cost_level = "CRITICAL"

        recommendation = self._get_recommendation(cost_level, join_count, has_subquery)

        return {
            "estimated_rows": estimated_rows,
            "cost_level": cost_level,
            "complexity_score": complexity_score,
            "joins": join_count,
            "has_aggregation": has_aggregation,
            "has_subquery": has_subquery,
            "has_cte": has_cte,
            "tables_scanned": list(tables),
            "recommendation": recommendation,
        }

    def _get_recommendation(
        self, cost_level: str, joins: int, has_subquery: bool
    ) -> str:
        if cost_level == "LOW":
            return "Query is efficient. No optimizations needed."
        elif cost_level == "MEDIUM":
            return "Consider adding filters or limiting columns to improve performance."
        elif cost_level == "HIGH":
            hints = []
            if joins > 2:
                hints.append("Review join conditions and consider indexes.")
            if has_subquery:
                hints.append(
                    "Consider rewriting subqueries as CTEs for better optimization."
                )
            return " ".join(hints) or "Add filters to reduce scanned rows."
        return "Query may be very expensive. Consider adding LIMIT, filters, or partitioning."
