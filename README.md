# ShadeSathi

ShadeSathi is a multilingual sales assistant and lightweight order workspace for small Bangladeshi makeup and skincare sellers who sell through Facebook pages or small websites. It helps answer repetitive shade, stock, order-status and shop-policy questions using the catalog, customer-owned orders and the shop's own documents.

## Why a small shop would pay

The target customer is an independent cosmetics seller handling dozens of daily inbox questions. ShadeSathi returns current stock and order details from one database, keeps orders and customer history together, and answers policy questions from the seller's own documents. This reduces repeated manual replies and stock mistakes compared with a paper ledger, spreadsheet or Facebook inbox alone. A practical model is a monthly subscription per shop, with an optional one-time catalog and policy setup fee; a per-order commission is another option.

## Setup

Requirements: Python 3.12, uv, and Docker Compose. Copy `.env.example` to `.env`; set a private database password, a random `JWT_SECRET` of at least 32 characters, and an OpenAI-compatible `LLM_API_KEY`.

```bash
cp .env.example .env
# edit .env secrets
docker compose up --build -d
docker compose ps
```

The backend runs Alembic migrations automatically at startup. Postgres uses the pgvector image; Compose starts the multilingual E5 embedding service and waits for both dependencies. Load products and accounts, then ingest the included shop policies:

```bash
docker compose exec backend python scripts/seed_products.py
docker compose exec backend python scripts/seed_users_orders.py
docker compose exec backend python scripts/ingest.py
```

Local web app: <http://localhost:8002/>. Swagger: <http://localhost:8002/docs>. MCP streamable HTTP endpoint: <http://localhost:8002/mcp>.

### Demo accounts

- Admin: `admin@shadesathi.demo` / `ShadeSathiDemo!26`
- Customer: `farhana@shadesathi.demo` / `ShadeSathiDemo!26`

These are local demo credentials; replace them before any public deployment.

## API examples

Register a customer:

```bash
curl -X POST http://localhost:8002/api/v1/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"buyer@example.com","password":"change-me-123","full_name":"Ayesha Rahman"}'
```

Login and save the returned token:

```bash
curl -X POST http://localhost:8002/api/v1/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"admin@shadesathi.demo","password":"ShadeSathiDemo!26"}'
```

Admin product CRUD uses `Authorization: Bearer $TOKEN`:

```bash
curl 'http://localhost:8002/api/v1/products?category=foundation&skin_type=oily&in_stock=true'
curl -X POST http://localhost:8002/api/v1/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Demo Foundation — Medium Warm","slug":"demo-foundation-medium-warm","brand":"Rongdhonu Beauty","category":"foundation","price":1290,"stock":8,"shelf_life_months":24,"specs":{"skin_type":"oily","shade":"Medium 03","undertone":"warm","finish":"natural","volume":"30 ml","ingredients":["castor seed oil"],"vegan":true}}'
```

Use the returned product `id` to update or remove it:

```bash
curl -X PATCH http://localhost:8002/api/v1/products/PRODUCT_ID -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \\
  -d '{"price":1190,"stock":10}'
curl -X DELETE http://localhost:8002/api/v1/products/PRODUCT_ID -H "Authorization: Bearer $TOKEN"
```

Create and view orders at `POST /api/v1/orders` and `GET /api/v1/orders`; customers see only their own orders. Admins can update status with `PATCH /api/v1/orders/{id}/status`. Chat accepts recent messages:

```bash
curl -X POST http://localhost:8002/api/v1/chat -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Show me an in-stock warm foundation under 1500 taka"}]}'
```

## Data flows

```mermaid
flowchart LR
  Client --> Controller[API controller /api/v1]
  Controller --> Depends[Depends: DB, user, role]
  Depends --> Service --> Repository --> Postgres --> Schema[Pydantic response]
  Chat[Chat controller] --> ChatService --> LLM[LLM integration]
  LLM --> Decide[Model selects tool] --> Tool[DB or policy tool]
  Tool --> Repo[Repository and services] --> LLM --> Answer
  Ingest[Policy files] --> Chunks --> Embed[Embedding service] --> Vector[(pgvector)]
  Question --> QueryEmbed --> Vector --> Retrieved[Relevant chunks or explicit no-result]
  Retrieved --> LLM
  MCPClient --> MCP[HTTP /mcp or stdio] --> MCPTools[Tools, resource, prompt] --> Services --> Postgres
  Register --> Hash[Argon2 password hash] --> Users[(users table)]
  Login --> JWT[Expiring JWT]
  Request --> Verify[Verify JWT and read role from DB] --> Depends
```

## MCP

The Python MCP server can run over stdio:

```bash
uv run python -m app.mcp_server
```

Example Claude Desktop configuration:

```json
{"mcpServers":{"shadesathi":{"command":"uv","args":["--directory","/absolute/path/to/ShadeSathi","run","python","-m","app.mcp_server"],"env":{"DB_HOST":"localhost","DB_PORT":"5433"}}}}
```

The server exposes `search_products`, `low_stock_report`, the `shop://catalog/summary` resource and the `new_arrival_post` Bangla prompt.

## Deployment

`render.yaml` provisions a Docker web service and Postgres. Set `LLM_API_KEY` and `EMBEDDING_BASE_URL` in Render. The bundled multilingual CPU embedding container may be too heavy for a small Render instance; use a hosted multilingual embedding API that returns 384-dimensional E5-compatible vectors if it exceeds available memory. The backend must be configured with that API's base URL and any required credentials before ingesting documents. The live Swagger page is `/docs`.

## Submission links

- Git repository: [Add repository link](https://github.com/)
- Google Drive demo video: [Add shareable video link](https://drive.google.com/)
- Live Swagger: [Add Render `/docs` link](https://render.com/)
