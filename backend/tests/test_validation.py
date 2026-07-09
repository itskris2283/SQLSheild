import pytest
from validation.ast_parser import ASTParser
from validation.query_validator import QueryValidator
from validation.guardrails import Guardrails
from validation.cost_estimator import CostEstimator
from validation.sql_explainer import SQLExplainer


class TestASTParser:
    def setup_method(self):
        self.parser = ASTParser()

    def test_parse_simple_select(self):
        ast = self.parser.parse("SELECT * FROM sales")
        assert len(ast) == 1
        assert self.parser.get_statement_types(ast) == {"SELECT"}

    def test_extract_table_names(self):
        ast = self.parser.parse(
            "SELECT * FROM sales JOIN customers ON sales.customer_id = customers.id"
        )
        tables = self.parser.extract_table_names(ast)
        assert "sales" in tables
        assert "customers" in tables

    def test_has_subquery(self):
        ast = self.parser.parse(
            "SELECT * FROM sales WHERE id IN (SELECT product_id FROM inventory)"
        )
        assert self.parser.has_subquery(ast)

    def test_no_subquery(self):
        ast = self.parser.parse("SELECT * FROM sales")
        assert not self.parser.has_subquery(ast)

    def test_has_aggregation(self):
        ast = self.parser.parse("SELECT SUM(amount) FROM sales")
        assert self.parser.has_aggregation(ast)

    def test_count_joins(self):
        ast = self.parser.parse(
            "SELECT * FROM a JOIN b ON a.id = b.id JOIN c ON b.id = c.id"
        )
        assert self.parser.count_joins(ast) == 2

    def test_extract_functions(self):
        ast = self.parser.parse("SELECT COUNT(*), SUM(amount) FROM sales")
        funcs = self.parser.extract_functions(ast)
        assert any("COUNT" in f.upper() for f in funcs)
        assert any("SUM" in f.upper() for f in funcs)

    def test_has_cte(self):
        ast = self.parser.parse("WITH cte AS (SELECT * FROM sales) SELECT * FROM cte")
        assert self.parser.has_cte(ast)


class TestQueryValidator:
    def setup_method(self):
        self.validator = QueryValidator()

    def test_valid_select(self):
        valid, msg = self.validator.validate("SELECT * FROM sales")
        assert valid
        assert msg == "Query is valid."

    def test_block_delete(self):
        valid, msg = self.validator.validate("DELETE FROM sales")
        assert not valid
        assert "DELETE" in msg

    def test_block_drop(self):
        valid, msg = self.validator.validate("DROP TABLE sales")
        assert not valid
        assert "DROP" in msg

    def test_block_insert(self):
        valid, msg = self.validator.validate("INSERT INTO sales VALUES (1)")
        assert not valid

    def test_block_update(self):
        valid, msg = self.validator.validate("UPDATE sales SET amount = 0")
        assert not valid

    def test_block_alter(self):
        valid, msg = self.validator.validate("ALTER TABLE sales ADD COLUMN test INT")
        assert not valid

    def test_block_multiple_statements(self):
        valid, msg = self.validator.validate(
            "SELECT * FROM sales; SELECT * FROM customers"
        )
        assert not valid
        assert "Multiple statements" in msg or "SELECT" in msg

    def test_classify_simple(self):
        cls = self.validator.classify_query("SELECT * FROM sales")
        assert cls == "SIMPLE_SELECT"

    def test_classify_aggregate(self):
        cls = self.validator.classify_query("SELECT SUM(amount) FROM sales")
        assert cls == "AGGREGATE"

    def test_classify_join(self):
        cls = self.validator.classify_query(
            "SELECT * FROM sales JOIN customers ON sales.customer_id = customers.id"
        )
        assert cls == "JOIN"

    def test_classify_complex(self):
        cls = self.validator.classify_query(
            "WITH cte AS (SELECT * FROM sales) SELECT * FROM cte"
        )
        assert cls == "COMPLEX"


class TestGuardrails:
    def setup_method(self):
        self.guardrails = Guardrails()

    def test_safe_select(self):
        result = self.guardrails.check("SELECT * FROM sales")
        assert result["safe"]
        assert result["risk_level"] == "SAFE"

    def test_block_delete(self):
        result = self.guardrails.check("DELETE FROM customers")
        assert not result["safe"]
        assert result["risk_level"] == "BLOCKED"

    def test_block_update(self):
        result = self.guardrails.check("UPDATE sales SET amount = 0")
        assert not result["safe"]

    def test_block_insert(self):
        result = self.guardrails.check("INSERT INTO sales VALUES (1)")
        assert not result["safe"]

    def test_block_drop(self):
        result = self.guardrails.check("DROP TABLE sales")
        assert not result["safe"]

    def test_block_create(self):
        result = self.guardrails.check("CREATE TABLE test (id INT)")
        assert not result["safe"]

    def test_block_truncate(self):
        result = self.guardrails.check("TRUNCATE TABLE sales")
        assert not result["safe"]

    def test_block_grant(self):
        result = self.guardrails.check("GRANT ALL ON sales TO admin")
        assert not result["safe"]

    def test_block_revoke(self):
        result = self.guardrails.check("REVOKE ALL ON sales FROM admin")
        assert not result["safe"]

    def test_block_sleep_function(self):
        result = self.guardrails.check("SELECT pg_sleep(10)")
        assert not result["safe"]

    def test_block_system_schema(self):
        result = self.guardrails.check("SELECT * FROM pg_catalog.pg_class")
        assert not result["safe"]

    def test_block_multiple_statements(self):
        result = self.guardrails.check("SELECT 1; SELECT 2")
        assert not result["safe"]


class TestCostEstimator:
    def setup_method(self):
        self.estimator = CostEstimator()

    def test_simple_select_low_cost(self):
        cost = self.estimator.estimate("SELECT * FROM sales")
        assert cost["cost_level"] in ("LOW", "MEDIUM")
        assert cost["joins"] == 0
        assert not cost["has_aggregation"]

    def test_join_increases_cost(self):
        simple = self.estimator.estimate("SELECT * FROM sales")
        join_q = self.estimator.estimate(
            "SELECT * FROM sales JOIN customers ON sales.customer_id = customers.id"
        )
        assert join_q["complexity_score"] >= simple["complexity_score"]

    def test_aggregation_cost(self):
        cost = self.estimator.estimate("SELECT SUM(amount) FROM sales")
        assert cost["has_aggregation"]

    def test_subquery_cost(self):
        cost = self.estimator.estimate(
            "SELECT * FROM sales WHERE id IN (SELECT product_id FROM inventory)"
        )
        assert cost["has_subquery"]

    def test_cte_cost(self):
        cost = self.estimator.estimate(
            "WITH cte AS (SELECT * FROM sales) SELECT * FROM cte"
        )
        assert cost["has_cte"]

    def test_recommendation_low(self):
        cost = self.estimator.estimate("SELECT * FROM sales")
        assert "efficient" in cost["recommendation"].lower()


class TestSQLExplainer:
    def setup_method(self):
        self.explainer = SQLExplainer()

    def test_simple_explain(self):
        explanation = self.explainer.explain("SELECT * FROM sales", "Show all sales")
        assert "sales" in explanation.lower()

    def test_aggregate_explain(self):
        explanation = self.explainer.explain(
            "SELECT SUM(amount) FROM sales WHERE quarter='Q1'", "Total Q1 sales"
        )
        assert "sum" in explanation.lower() or "aggregat" in explanation.lower()

    def test_join_explain(self):
        explanation = self.explainer.explain(
            "SELECT * FROM sales JOIN customers ON sales.customer_id = customers.id",
            "Sales with customer data",
        )
        assert "join" in explanation.lower()

    def test_without_question(self):
        explanation = self.explainer.explain("SELECT * FROM sales", "")
        assert explanation
