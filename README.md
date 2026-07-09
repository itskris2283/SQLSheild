# SQLShield — Enterprise Text-to-SQL Platform with Guardrails

SQLShield is a production-quality, full-stack AI system that converts natural language into SQL queries while enforcing strict safety, validation, explainability, and observability mechanisms. It is **not** a chatbot or a simple "LLM → SQL" wrapper — it is an enterprise-grade AI database assistant focused on security, explainability, guardrails, query validation, cost estimation, schema awareness, analytics, and user trust.

## Problem Statement

Modern organizations want to let non-technical users query databases using natural language. However, LLM-generated SQL can be dangerous — it may delete data, access system tables, or execute costly queries that degrade performance. SQLShield solves this by wrapping SQL generation in a multi-layer security and validation pipeline.

## Architecture

```
User Question
    │
    ▼
Schema Understanding ────► Context Retrieval
    │
    ▼
LLM SQL Generation ──────► OpenRouter API
    │
    ▼
SQL Validation ───────────► SQLGlot AST Parsing
    │
    ▼
Guardrails ───────────────► Block DELETE, DROP, etc.
    │
    ▼
Cost Estimation ──────────► Rows, Joins, Complexity
    │
    ▼
Execution ────────────────► Read-only PostgreSQL
    │
    ▼
Natural Language Explanation
    │
    ▼
Frontend Visualization ───► Tables + Charts
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 18, TypeScript, Vite, TailwindCSS, shadcn/ui, TanStack Query, Recharts, Framer Motion, Monaco Editor, React Router, Lucide React |
| **Backend** | FastAPI, AsyncIO, Uvicorn, Pydantic v2 |
| **Database** | PostgreSQL (primary), optional MongoDB for analytics |
| **Validation** | SQLGlot (AST parsing), sqlparse |
| **LLM** | OpenRouter (meta-llama/llama-3.2-3b-instruct:free, qwen/qwen-3-32b:free) |

## Guardrails

The system **strictly blocks** these operations:

- `DELETE`, `UPDATE`, `INSERT` — Data modification
- `ALTER`, `DROP`, `TRUNCATE`, `CREATE` — Schema changes
- `GRANT`, `REVOKE` — Permission changes
- UNION-based injections
- Multiple statements in one query
- Subqueries accessing system tables (`pg_catalog`, `information_schema`)
- Dangerous functions (`pg_sleep`, `xp_cmdshell`, etc.)

## SQL Validation Pipeline

1. **AST Parsing** — SQLGlot parses the query into an Abstract Syntax Tree
2. **Statement Type Check** — Only `SELECT` and `WITH` statements are allowed
3. **Keyword Scan** — Dangerous keywords are blocked at the string level
4. **System Schema Check** — Queries targeting system catalogs are rejected
5. **Function Check** — Dangerous/harmful functions are blocked
6. **Multi-statement Detection** — Only single statements are permitted

## Cost Estimation

Before execution, every query is analyzed for:

- **Estimated rows scanned** — Based on complexity, joins, subqueries
- **Join count** — Each join multiplies the cost
- **Aggregation presence** — SUM, COUNT, AVG add overhead
- **Subquery/CTE usage** — Nested queries increase cost
- **Complexity score** — Weighted metric combining all factors

**Cost classifications:** `LOW` | `MEDIUM` | `HIGH` | `CRITICAL`

## Schema Understanding

SQLShield automatically loads database schema from PostgreSQL `information_schema`:

- Table names, schemas, and sizes
- Column names, types, nullability, defaults
- Primary key detection
- Estimated row counts (from `pg_class`)

This schema is injected into the LLM prompt for accurate SQL generation.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/query` | Natural language → SQL → validated → executed |
| POST | `/api/v1/validate` | Validate raw SQL without executing |
| POST | `/api/v1/explain` | Get natural language explanation of SQL |
| GET | `/api/v1/history` | Query history with execution stats |
| GET | `/api/v1/analytics` | Usage metrics, cost distribution, daily activity |
| GET | `/api/v1/security` | Blocked queries, threats, attack attempts |
| GET | `/api/v1/schema` | Database schema information |
| GET | `/api/v1/health` | System health check |

## Project Structure

```
sqlshield/
├── backend/
│   ├── api/          # FastAPI routes, dependencies, Pydantic schemas
│   ├── core/         # Config, logging, constants
│   ├── database/     # PostgreSQL connection, schema loader, repositories
│   ├── llm/          # OpenRouter client, prompts, SQL generator
│   ├── validation/   # AST parser, query validator, guardrails, cost estimator, SQL explainer
│   ├── execution/    # Query executor, read-only checker, result formatter
│   ├── analytics/    # Query stats, security logs, metrics
│   ├── tests/        # 52+ tests (pytest)
│   ├── seed.py       # Database seeding script
│   └── run.py        # Entry point
├── frontend/
│   ├── src/
│   │   ├── pages/        # Dashboard, Playground, History, Analytics, Security, Settings
│   │   ├── components/   # Editor, charts, tables, analytics, layout
│   │   └── services/     # API client
│   └── package.json
└── README.md
```

## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+

### Backend Setup

```bash
# Create a PostgreSQL database
createdb sqlshield

# Install Python dependencies
cd sqlshield/backend
pip install -r requirements.txt

# Configure environment
# Edit .env with your database URL and OpenRouter API key:
# DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/sqlshield
# OPENROUTER_API_KEY=sk-or-v1-...

# Seed the database with sample data
python seed.py

# Start the backend
python run.py
```

### Frontend Setup

```bash
cd sqlshield/frontend
npm install
npm run dev
```

The frontend runs on `http://localhost:5173` and proxies API requests to the backend at `http://localhost:8000`.

## Running Locally

```bash
# Terminal 1: Backend
cd sqlshield/backend
python run.py

# Terminal 2: Frontend
cd sqlshield/frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

## Example Questions

- "Show battery sales in Q1"
- "Top 10 customers by revenue"
- "Average inventory by category"
- "Products with low stock"
- "Monthly sales trends"
- "Revenue by supplier"

## Design Decisions

### Why PostgreSQL over MongoDB?
PostgreSQL offers robust SQL support, ACID compliance, and the `information_schema` that enables automatic schema discovery. For an analytics-focused SQL tool, relational integrity is essential.

### Why SQLGlot?
SQLGlot provides a full SQL parser that builds ASTs across multiple dialects. It handles edge cases that regex-based validation misses and enables precise analysis of query structure (joins, subqueries, CTEs).

### Why OpenRouter?
OpenRouter provides access to multiple LLM providers through a single API, enabling fallback strategies. The free-tier models (Llama 3.2 3B) work well for SQL generation while keeping costs at zero.

### Why FastAPI?
FastAPI offers native async support, automatic OpenAPI docs, Pydantic validation, and excellent performance. It pairs naturally with async PostgreSQL drivers.

### Why React?
React's component model, ecosystem (TanStack Query, Recharts, Monaco), and TypeScript support make it ideal for building a data-intensive dashboard with complex state management.

### Why strict read-only mode?
Enterprise databases contain critical data. By enforcing read-only at every layer (LLM prompt, validation guardrails, query execution), SQLShield provides defense in depth against accidental or malicious data modification.

### Why AST validation?
String-based validation can be bypassed with comments, encoding, or complex syntax. AST validation operates on the parsed query structure, catching injections and dangerous patterns that string matching misses.

## Testing

```bash
cd sqlshield/backend
python -m pytest tests/ -v
```

52 tests covering:
- AST parsing (8 tests)
- Query validation (11 tests)
- Guardrails (11 tests)
- Cost estimation (6 tests)
- SQL explanation (4 tests)
- Read-only checker (8 tests)
- Result formatting (3 tests)
- API endpoints (6 tests)

## Future Improvements

- Multi-database support (MySQL, BigQuery, Snowflake)
- Role-based permissions and team workspaces
- Query optimization suggestions via `EXPLAIN ANALYZE`
- Fine-tuned SQL models for improved accuracy
- Semantic schema search (find tables by description)
- Enterprise SSO and audit trails
- Query caching and result pagination
- WebSocket streaming for real-time results
- Natural language query history search
