# FoodGene

FoodGene is a prototype nutrition and food-planning application. It combines a React web interface with a FastAPI backend and a separate, optional ML service. The goal is to help users explore meal plans and related food and agriculture concepts; generated nutrition content is informational and is not medical advice.

## Problem statement

Meal planning can be difficult to tailor to dietary preferences, allergies, and calorie targets. FoodGene provides a place to capture preferences, request meal plans, and explore food scanning, crop-yield, and research-summary workflows. Several of the latter workflows are currently demonstrations or placeholders rather than production ML integrations.

## Features

- React pages for login, profile and questionnaire workflows, meal planning, food requests, food scanning, crop-yield information, and research summaries.
- A FastAPI backend with health, authentication, profile, meal-plan, and feature endpoints.
- OpenAI-backed meal generation when an API key is configured; a sample plan is returned when it is not.
- Optional SMTP or SendGrid email delivery.
- SQLite engine initialization and SQLAlchemy models.
- Separate Python ML/model modules and an optional ML API project.

### Current implementation status

Meal plans and user state in the main backend are held in process memory, so they are lost when the backend restarts. Several `/api/v1` endpoints return mock/demo data; their presence does not indicate a production scanner, crop model, or research LLM integration. The standalone ML API cannot currently start because its prediction and health-check router modules are empty. It is not required for the frontend or main backend to start.

## Technology stack

- Frontend: React 19, TypeScript, Vite 7, React Router, Axios
- Backend: Python 3.11, FastAPI, Pydantic, SQLAlchemy, Uvicorn
- Authentication: JWT (`python-jose`) and Passlib Argon2 hashing
- Storage: SQLite for database initialization; current account and plan workflows use in-memory state
- Optional integrations: OpenAI, SMTP, SendGrid

## Architecture

```text
Browser
  └── React/Vite frontend (localhost:5173)
        └── HTTP API requests (localhost:8000)
              └── FastAPI application (backend/app.py)
                    ├── SQLite/SQLAlchemy initialization
                    ├── in-memory profile and meal-plan state
                    └── optional OpenAI and email integrations

Optional, separate ML API project: ml/app.py (port 8001; currently incomplete)
```

The Vite development server proxies `/api` requests to the main backend. The frontend API client uses `VITE_API_URL`, which defaults to `http://localhost:8000`.

## Project structure

```text
foodgene/
├── backend/                 # FastAPI app, SQLAlchemy models, auth, tests
│   ├── api/
│   ├── core/
│   ├── tests/
│   └── requirements.txt
├── frontend/                # React, TypeScript, and Vite application
│   ├── src/
│   ├── tests/
│   └── package.json
├── ml/                      # Optional model helpers and separate API project
│   ├── models/
│   ├── src/
│   └── requirements.txt
├── examples/                # Example request and response data
├── scripts/                 # Deployment and database helper scripts
├── tests/                   # Additional project tests
├── .env.example             # Backend and optional integration template
├── run_backend.py           # Backend entry point
├── START.bat / START.ps1    # Windows two-terminal startup helpers
└── setup.bat / setup.sh     # Dependency setup helpers
```

## Prerequisites

- Python 3.11
- Node.js 20.19+ or 22.12+ and npm (required by Vite 7)
- Git

## Setup

Run commands from the `foodgene` project root.

### Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt

Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env

Set-Location frontend
npm ci
Set-Location ..
```

`setup.bat` performs these setup steps automatically. It does not overwrite existing `.env` files.

### macOS/Linux

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt

cp .env.example .env
cp frontend/.env.example frontend/.env

npm --prefix frontend ci
```

`setup.sh` performs these setup steps automatically. It does not overwrite existing `.env` files.

## Environment configuration

Copy the templates to local `.env` files as shown above. Real `.env` files are ignored by Git; sanitized `*.env.example` templates remain trackable.

- `SECRET_KEY`: optional for local development (a temporary random key is used when unset); set a unique random value for deployments. Generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"`.
- `ENV`: set to `production` in production; the backend then requires `SECRET_KEY`.
- `CORS_ORIGINS`: comma-separated allowed browser origins; defaults to the `localhost` and `127.0.0.1` Vite addresses on port 5173.
- `VITE_API_URL`: frontend API URL; defaults to `http://localhost:8000`.
- `OPENAI_API_KEY`: optional; without it, meal generation uses the built-in sample plan.
- `EMAIL_PROVIDER`, `SMTP_SERVER`, `SMTP_PORT`, `SENDER_EMAIL`, `SENDER_PASSWORD`: optional SMTP settings.
- `SENDGRID_KEY` and `SENDGRID_API_KEY`: optional SendGrid settings used by different existing email routes.
- `DEV_LOGIN_USERNAME` and `DEV_LOGIN_PASSWORD`: optional credentials for the legacy `/auth/login` endpoint. Leave both unset to keep that endpoint disabled.
- `DATABASE_URL`: optional SQLAlchemy URL. By default, the database file is resolved beside the project, independent of the current working directory. Local database files are preserved and ignored by Git.

Never commit real credentials. Credentials previously present in a tracked environment template should be rotated; see the security note below.

## Run the application

Start the backend from the project root:

```powershell
.\.venv\Scripts\python.exe run_backend.py
```

Or run Uvicorn directly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal:

```powershell
Set-Location frontend
npm run dev
```

The cross-platform-independent Windows convenience scripts are `START.bat` and `START.ps1`; each opens the backend and frontend in separate terminals.

- Frontend: <http://localhost:5173>
- Backend health: <http://localhost:8000/health>
- Interactive backend API documentation: <http://localhost:8000/docs>

The backend initializes the SQLAlchemy metadata on startup. It does not require the existing local database to contain user data. The current user and meal-plan flows are in-memory and are not persisted to SQLite.

## Optional ML service

The `ml` directory contains model/helper code and a separate FastAPI application intended for port 8001. It is not needed to run the main app. Its current API cannot be launched because `ml/src/api/predict.py` and `ml/src/api/healthcheck.py` do not yet define the routers imported by `ml/app.py`. The model helper modules include demo/heuristic behavior; no trained model artifacts are included. Do not treat this service as production-ready.

## Tests and checks

From the project root, with the backend virtual environment activated:

```powershell
python -m pytest backend/tests
```

Frontend checks:

```powershell
Set-Location frontend
npm run build
npm test -- --passWithNoTests
```

The Jest setup is present, but there are currently no frontend Jest test cases. The TypeScript project check can be run with `npx tsc --build`; existing TypeScript errors are listed under known limitations.

## Known limitations

- The signup, questionnaire, and login workflow has a known integration issue and needs a dedicated follow-up; this cleanup does not redesign authentication.
- Account and plan state is in-memory and is lost on restart.
- Some scanner, crop-yield, profile, food-request, and research-summary API responses are mock/demo implementations.
- The scanner endpoint currently has no authentication dependency; its existing tests also expect a different request/response contract and fail.
- Meal generation without an OpenAI key returns sample content; AI output is not clinically validated.
- The standalone ML API is incomplete and does not currently start.
- Existing TypeScript errors prevent a clean `tsc --build`, although the Vite production build succeeds.
- `npm audit --omit=dev` is clean; the full audit still reports moderate issues in the development/test dependency tree. No forced downgrade of Jest was applied.
- This prototype has not been assessed for production deployment or handling real health data.

## Security and Git history

The current environment template previously contained non-placeholder mail credentials and was committed. Those credentials should be rotated even though the working template has been sanitized. Removing them from the current files does not remove them from Git history. Before making the repository public, review the history and arrange credential-history cleanup with repository collaborators; history rewriting and force-pushing are intentionally not performed by this cleanup.
