# ShadeSathi

ShadeSathi is a multilingual cosmetics sales assistant and catalog workspace for small Bangladeshi beauty shops. It combines a searchable product catalog, authenticated customer orders, low stock reporting, policy aware AI chat, and an MCP server in one FastAPI application.

## Live deployment

- App: <https://shadesathi-api.onrender.com/>
- API documentation: <https://shadesathi-api.onrender.com/docs>
- Health: <https://shadesathi-api.onrender.com/health>
- Database and pgvector health: <https://shadesathi-api.onrender.com/health/db>
- Repository: <https://github.com/jannat-miftahul/ShadeSathi>

The deployed catalog is seeded with 35 sample products. Visitors can browse without an account; sign in or register to place orders and use the sales assistant. There is no public demo administrator account.

## Features

- Product search and category filtering, with stock and BDT prices.
- Authenticated customer registration, login, and order history.
- Admin protected product management, order status updates, and low stock reporting.
- Sales chat with product and order tools plus retrieval from shop policy documents.
- English, Bangla, and Banglish chat support.
- MCP tools, a catalog summary resource, and a Bangla new arrival prompt over streamable HTTP or stdio.
- PostgreSQL with pgvector, Alembic migrations, Docker Compose, and a Render Blueprint.

## Local development with Docker Compose

Requirements: Docker with Compose, and an OpenAI API key for chat. The local Compose stack uses PostgreSQL with pgvector and a multilingual E5 embeddings container.

1. Create the local environment file and set a database password, a random `JWT_SECRET` with at least 32 characters, and your OpenAI API key:

   ```bash
   cp .env.example .env
   ```

2. Start the app, database, and embeddings service:

   ```bash
   docker compose up --build -d
   docker compose ps
   ```

   Database migrations run automatically when the backend starts. Check the service at <http://localhost:8002/health> and open the app at <http://localhost:8002/>.

3. Load the sample catalog and local demo accounts, then index the included shop policies:

   ```bash
   docker compose exec backend python scripts/seed_products.py
   docker compose exec backend python scripts/seed_users_orders.py
   docker compose exec backend python scripts/ingest.py
   ```

4. Open the interactive API docs at <http://localhost:8002/docs>. The local MCP streamable HTTP endpoint is <http://localhost:8002/mcp>.

The local-only demo accounts created by `seed_users_orders.py` are:

- Admin: `admin@shadesathi.demo` / `ShadeSathiDemo!26`
- Customer: `farhana@shadesathi.demo` / `ShadeSathiDemo!26`

Do not use these credentials in a public deployment.

### Run Uvicorn outside Docker

The database and embeddings services still need to be running. Install dependencies and start those services first:

```bash
uv sync --dev
docker compose up -d db embeddings
```

The `.env.example` values target the host ports exposed by Compose (`5433` for PostgreSQL and `8080` for embeddings). Apply migrations and run the API:

```bash
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The app will be at <http://localhost:8000/> and the docs at <http://localhost:8000/docs>. In another terminal, load local demo data with `uv run python scripts/seed_products.py`, `uv run python scripts/seed_users_orders.py`, and `uv run python scripts/ingest.py`.

## Configuration

Copy `.env.example` to `.env` for local development. Important settings:

| Variable | Purpose |
| --- | --- |
| `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | PostgreSQL connection |
| `JWT_SECRET` | Signing key for expiring access tokens; use at least 32 random characters |
| `OPENAI_API_KEY` | OpenAI chat and embedding API access |
| `OPENAI_MODEL` | Chat model; defaults to `gpt-5.6-sol` |
| `EMBEDDING_PROVIDER` | `tei` locally, `openai` on Render |
| `EMBEDDING_MODEL` | Local multilingual E5 or OpenAI `text-embedding-3-small` |
| `EMBEDDING_DIMENSION` | Vector size; configured as `384` |

Keep `.env` private. It is ignored by Git. Never paste secrets into source files or commit them.

## Render deployment

The root `render.yaml` is a Blueprint for the Docker web service and PostgreSQL database. In the Render dashboard, create a Blueprint from this repository and provide `OPENAI_API_KEY` when prompted. The Blueprint generates `JWT_SECRET`, connects the database, and configures OpenAI chat and embeddings. The web service applies database migrations at startup, loads the sample catalog, and ingests the shop policies once.

The current deployment uses the free plan. Free services can take time to wake after inactivity, and the free database has a scheduled expiry; check the Render dashboard for its current status and retention date.

## API examples

Register a customer:

```bash
curl -X POST http://localhost:8002/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"buyer@example.com","password":"change-me-123","full_name":"Ayesha Rahman"}'
```

Log in to get a bearer token:

```bash
curl -X POST http://localhost:8002/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"buyer@example.com","password":"change-me-123"}'
```

List in-stock foundations:

```bash
curl 'http://localhost:8002/api/v1/products?category=foundation&in_stock=true'
```

Ask the sales assistant (replace `$TOKEN` with the login token):

```bash
curl -X POST http://localhost:8002/api/v1/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Show me an in-stock warm foundation under 1500 taka"}]}'
```

Customer orders are available at `POST /api/v1/orders` and `GET /api/v1/orders`. Admin only product, inventory, and order-management endpoints are listed in Swagger.

## MCP

Run the MCP server over stdio:

```bash
uv run python -m app.mcp_server
```

Example Claude Desktop configuration (replace the directory with the absolute local path):

```json
{
  "mcpServers": {
    "shadesathi": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/ShadeSathi", "run", "python", "-m", "app.mcp_server"],
      "env": {"DB_HOST": "localhost", "DB_PORT": "5433"}
    }
  }
}
```

The server exposes `search_products`, `low_stock_report`, the `shop://catalog/summary` resource, and the `new_arrival_post` prompt.

## Project layout

```text
app/                 FastAPI routes, services, models, integrations, MCP server
alembic/             Database migrations
data/knowledge/      Shop policy documents used by retrieval
scripts/             Product, demo user/order, and policy ingestion scripts
tests/               Automated tests
Dockerfile           Production container image
docker-compose.yml   Local API, PostgreSQL, and embeddings stack
render.yaml          Render Blueprint
```
