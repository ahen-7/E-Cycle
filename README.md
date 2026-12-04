# E-CYCLE

## Backend deployment

Install the backend runtime dependencies from the repository root:

```sh
python -m pip install -r backend/requirements.txt
```

Configure these environment variables for deployment:

- `ECYCLE_DATABASE_URL`: optional PostgreSQL connection URL. When set, the
  backend uses PostgreSQL through Psycopg 3. When unset, it uses SQLite.
- `ECYCLE_DB_PATH`: SQLite file path used when `ECYCLE_DATABASE_URL` is unset.
  If also unset, the backend uses `backend/e_cycle.db` for local development.
  Existing SQLite records are not automatically copied to PostgreSQL.
- `ECYCLE_CORS_ORIGINS`: comma-separated, explicit frontend origins, for example
  `https://ecycle.example.org`. If unset or empty, it defaults to
  `http://localhost:5173`; wildcard origins are rejected.
- `VITE_API_URL`: backend base URL used when building the React frontend. If
  unset, the frontend keeps its local-development fallback,
  `http://127.0.0.1:8000`.

Run the ASGI application from `backend` without the development reload option:

```sh
uvicorn main:app --host 0.0.0.0 --port "${PORT:-8000}"
```

For SQLite deployments, keep the database file on persistent storage. Include
the backend knowledge base and processed training CSVs in the deployed
application.
