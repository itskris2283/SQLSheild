from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ColumnMetadata:
    name: str
    data_type: str
    nullable: bool
    default: Optional[str]
    is_primary_key: bool


@dataclass
class TableMetadata:
    name: str
    schema: str
    columns: list[ColumnMetadata]
    row_count: int
    size: Optional[str] = None

    @property
    def column_names(self) -> list[str]:
        return [c.name for c in self.columns]

    @property
    def primary_keys(self) -> list[str]:
        return [c.name for c in self.columns if c.is_primary_key]


@dataclass
class DatabaseMetadata:
    tables: list[TableMetadata] = field(default_factory=list)

    def get_table(self, name: str) -> Optional[TableMetadata]:
        for t in self.tables:
            if t.name == name:
                return t
        return None

    def to_schema_prompt(self) -> str:
        lines = ["Database Schema:"]
        for table in self.tables:
            lines.append(f"  {table.name} ({', '.join(table.column_names)})")
        return "\n".join(lines)
