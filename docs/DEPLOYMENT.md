# Production Deployment Guide

## Recommended Approach

- Deploy the backend and frontend as separate containers.
- Host Ollama on the same network to keep inference local.
- Use a reverse proxy (Nginx, Caddy, or a managed gateway) for TLS termination.

## Backend

- Set `APP_ENV=production` and a secure `DATABASE_URL`.
- Use `uvicorn` with multiple workers and a process manager.
- Set `CORS_ORIGINS` to the production frontend domain.

## Frontend

- Set `NEXT_PUBLIC_API_BASE_URL` to the public API endpoint.
- Build using `npm run build` and serve with `next start`.

## Ollama

- Pull the desired model before startup: `ollama pull gemma:2b`.
- Ensure the Ollama service is only reachable from the backend network.

## Observability

- Enable structured logging from FastAPI.
- Monitor latency, error rate, and token throughput.

## Database

- For PostgreSQL migration, update `DATABASE_URL` to `postgresql+asyncpg://...`.
- Run migrations before deployment.
