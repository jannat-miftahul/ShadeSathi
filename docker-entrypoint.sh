#!/bin/sh
set -eu

alembic upgrade head
if [ "${SEED_DEMO_CATALOG:-false}" = "true" ]; then
    python scripts/seed_products.py
fi
if [ "${INGEST_KNOWLEDGE_ON_START:-false}" = "true" ]; then
    python scripts/ingest.py
fi
exec "$@"
