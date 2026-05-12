# yak-ssok-be

FastAPI backend bootstrap for the Yak-Ssok voice AI medication assistant.

## Stack

- FastAPI
- MongoDB
- Beanie ODM
- JWT access/refresh authentication
- Docker Compose

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Open the API docs:

- Swagger UI: http://localhost:8000/docs
- Mongo Express: http://localhost:8081

## Local Development

Start MongoDB first:

```bash
cp .env.example .env
docker compose up -d mongo mongo-express
```

Install dependencies and run the app:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Environment

Copy `.env.example` to `.env` and change secrets before deployment.

Important values:

- `MONGO_URI`: MongoDB connection string.
- `MONGO_DB_NAME`: Application database name.
- `JWT_SECRET_KEY`: Secret used to sign JWTs.
- `DEFAULT_PHONE_REGION`: Region used when parsing local phone numbers. Defaults to `KR`.

## Auth API

Base path: `/api/v1/auth`

- `POST /signup`: Create a user with `phone_number`, `password`, and `name`.
- `POST /login`: Issue access and refresh tokens.
- `POST /refresh`: Rotate refresh token and issue a new token pair.
- `POST /logout`: Revoke a refresh token.
- `GET /me`: Return the current user from a bearer access token.

Phone numbers are normalized to E.164 before storage. For example,
`010-1234-5678` is stored as `+821012345678`.

## Tests

Tests expect MongoDB to be reachable with the credentials from `.env.example`.

```bash
docker compose up -d mongo
pytest
```
