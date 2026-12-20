# Contributing Guidelines

1. Create a feature branch from `main`.
2. Keep frontend (`frontend/`) and backend (`backend/`) responsibilities strictly separated.
3. Never commit `.env`, API keys, credentials, or copyrighted full news articles/photos.
4. Add or update automated tests (`backend/tests/` and frontend typecheck/build) for every change.
5. Update `DEVELOPMENT_STATUS.md` honestly when completing features or identifying limitations.
6. Verify that database schema changes include an Alembic migration (`alembic revision --autogenerate -m "..."`).
