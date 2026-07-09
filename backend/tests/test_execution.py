import pytest
from execution.readonly import ReadOnlyChecker
from execution.result_formatter import ResultFormatter


class TestReadOnlyChecker:
    def test_select_is_readonly(self):
        result = ReadOnlyChecker.check("SELECT * FROM sales")
        assert result["readonly"]

    def test_delete_not_readonly(self):
        result = ReadOnlyChecker.check("DELETE FROM sales")
        assert not result["readonly"]

    def test_update_not_readonly(self):
        result = ReadOnlyChecker.check("UPDATE sales SET amount = 0")
        assert not result["readonly"]

    def test_insert_not_readonly(self):
        result = ReadOnlyChecker.check("INSERT INTO sales VALUES (1)")
        assert not result["readonly"]

    def test_drop_not_readonly(self):
        result = ReadOnlyChecker.check("DROP TABLE sales")
        assert not result["readonly"]

    def test_alter_not_readonly(self):
        result = ReadOnlyChecker.check("ALTER TABLE sales ADD COLUMN x INT")
        assert not result["readonly"]

    def test_ensure_readonly_returns_none_for_select(self):
        assert ReadOnlyChecker.ensure_readonly("SELECT 1") is None

    def test_ensure_readonly_returns_reason_for_delete(self):
        reason = ReadOnlyChecker.ensure_readonly("DELETE FROM sales")
        assert reason is not None


class TestResultFormatter:
    def test_format_success(self):
        results = {
            "success": True,
            "columns": ["id", "name"],
            "rows": [[1, "Alice"], [2, "Bob"]],
            "row_count": 2,
            "total_available": 2,
        }
        formatted = ResultFormatter.format(results)
        assert formatted["row_count"] == 2
        assert len(formatted["rows"]) == 2
        assert formatted["columns"] == ["id", "name"]
        assert formatted["rows"][0]["id"] == 1

    def test_format_failure(self):
        results = {
            "success": False,
            "error": "Something broke",
            "columns": [],
            "rows": [],
            "row_count": 0,
        }
        formatted = ResultFormatter.format(results)
        assert formatted["error"] == "Something broke"

    def test_to_csv(self):
        results = {
            "columns": ["id", "name"],
            "rows": [[1, "Alice"], [2, "Bob"]],
            "row_count": 2,
            "total_available": 2,
        }
        csv = ResultFormatter.to_csv(results)
        assert "id,name" in csv
        assert "1,Alice" in csv
        assert "2,Bob" in csv
