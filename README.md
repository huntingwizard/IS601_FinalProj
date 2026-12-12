# Calculations App: Final Project

A FastAPI application where users register, log in, and manage their own calculations through full BREAD operations (Browse, Read, Edit, Add, Delete). It has a JWT-authenticated REST API, a Jinja2 front end with client-side validation, unit, integration, and Playwright end-to-end tests, and a GitHub Actions pipeline that tests the app, scans the image, and pushes it to Docker Hub.

**GitHub repository:** <https://github.com/huntingwizard/IS601_FinalProj>
**Docker Hub repository:** <https://hub.docker.com/r/huntingwizard/601_finalproj>

## Features

- User registration and login (username or email) with bcrypt password hashing and JWT access and refresh tokens
- BREAD endpoints for calculations, scoped to the logged-in user
- **Six operations:** addition, subtraction, multiplication, division, **modulus**, and **exponentiation**
- Front-end pages: home, register, login, dashboard (browse, add, delete), view (read), and edit with a live result preview
- Client-side validation that the server also enforces
- Unit, integration, and Playwright E2E tests with a coverage report
- CI/CD: Postgres service, test suites, Trivy vulnerability scan, Docker Hub deployment

## Additional Feature: Modulus and Exponentiation

Two new operations were added on top of the BREAD feature set. Like division, both are applied left to right across two or more numbers.

| Operation | Example input | How it is computed | Result |
|---|---|---|---|
| Modulus | `20, 7, 4` | (20 % 7) % 4 | 2 |
| Exponentiation | `2, 3, 2` | (2 ^ 3) ^ 2 | 64 |

Modulus follows Python semantics, so the result takes the sign of the divisor (`-7, 3` gives `2`).

**Validation rules**

| Case | Where it is caught | Response |
|---|---|---|
| Modulus by zero (any value after the first) | Pydantic schema | `422` |
| Zero raised to a negative power | Model | `400` |
| Negative base with a fractional exponent (would be a complex number) | Model | `400` |
| Result too large to represent (overflow or infinity) | Model | `400` |
| Updating a calculation into any of the above | Update route | `400`, saved data unchanged |

The browser checks the same rules before sending the request, and the server rejects them if the browser is bypassed.

**Files changed for this feature:** `app/schemas/calculation.py` (enum and zero-divisor rule), `app/models/calculation.py` (`Modulus` and `Exponentiation` subclasses and the factory), `app/operations/__init__.py` (`modulus` and `exponentiation` functions), `static/js/script.js` (`validateCalculation`), and the dashboard, edit, and view templates.

**No Alembic migration was needed.** The `type` column is a plain string with no database constraint on its values, and the new types are model subclasses, so the existing table already holds them.

## Project Structure

```
app/
  auth/          JWT creation and decoding, dependencies, Redis token blacklist
  core/          Settings (config.py)
  models/        SQLAlchemy models (User, Calculation and its subclasses)
  operations/    Plain arithmetic functions
  schemas/       Pydantic request and response schemas
  database.py    Engine, session, and Base
  main.py        FastAPI app, page routes, and API routes
templates/       Jinja2 pages (layout, index, login, register, dashboard, view, edit)
static/          CSS and JavaScript (static/js/script.js holds shared validation helpers)
tests/
  unit/          Arithmetic functions
  integration/   Models, schemas, auth, in-process app tests, and the BREAD API
  e2e/           Playwright browser tests
.github/workflows/   CI/CD pipeline
Dockerfile, docker-compose.yml, init-db.sh, pytest.ini, requirements.txt
```

## Running the Application

### With Docker Compose (recommended)

```bash
git clone <your-github-repo-link>
cd <repo-directory>
docker compose up --build
```

This starts the app, Postgres, and pgAdmin. The project folder is mounted into the container and uvicorn runs with `--reload`. Stop everything with `docker compose down`.

| Page | URL |
|---|---|
| Home | http://localhost:8000/ |
| Register | http://localhost:8000/register |
| Login | http://localhost:8000/login |
| Dashboard (browse, add, delete) | http://localhost:8000/dashboard |
| View a calculation (read) | http://localhost:8000/dashboard/view/{id} |
| Edit a calculation | http://localhost:8000/dashboard/edit/{id} |
| API docs (Swagger) | http://localhost:8000/docs |
| API docs (ReDoc) | http://localhost:8000/redoc |
| pgAdmin | http://localhost:5050 (`admin@example.com` / `admin`) |

### Without Docker for the app

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install --with-deps chromium
docker compose up -d db
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_db
uvicorn app.main:app --reload
```

## Using the Front End

1. Open `/register` and create an account. The password needs at least 8 characters with an uppercase letter, a lowercase letter, a number, and a special character.
2. Log in at `/login`. The JWT is stored in `localStorage` and you are redirected to the dashboard.
3. On the dashboard:
   - **Add:** choose one of the six operations, enter numbers separated by commas (for example `5, 10, 15`), and click Calculate.
   - **Browse:** the history table lists only your calculations.
   - **Read:** click **View** on a row.
   - **Edit:** click **Edit** to change the numbers. The result preview updates as you type, and the operation type cannot be changed once created.
   - **Delete:** click **Delete** (from the table or the view page) and confirm.

**Client-side checks:** at least two numbers, every entry must be a valid number, division and modulus by zero are blocked, and the exponentiation rules above are checked. The server enforces the same rules.

## API Endpoints

| Method | Path | Description | Auth |
|---|---|---|---|
| POST | `/auth/register` | Register a new user (201) | No |
| POST | `/auth/login` | Log in with JSON, returns access and refresh tokens | No |
| POST | `/auth/token` | Log in with form data (Swagger's Authorize button) | No |
| GET | `/calculations` | **Browse:** list your calculations | Yes |
| GET | `/calculations/{id}` | **Read:** get one calculation | Yes |
| PUT | `/calculations/{id}` | **Edit:** update the inputs and recompute | Yes |
| POST | `/calculations` | **Add:** create a calculation (201) | Yes |
| DELETE | `/calculations/{id}` | **Delete:** remove a calculation (204) | Yes |
| GET | `/health` | Health check | No |

Example body for `POST /calculations`:

```json
{ "type": "exponentiation", "inputs": [2, 3, 2] }
```

**Status codes:** `201` created, `204` deleted, `400` invalid id format, duplicate user, or a calculation that cannot be computed, `401` missing or invalid token or wrong credentials, `404` not found (including another user's calculation), and `422` the request body fails schema validation (unknown type, fewer than two inputs, non-numeric input, or division or modulus by zero on create).

## Manual Checks with OpenAPI

1. Open http://localhost:8000/docs.
2. Run `POST /auth/register`, then `POST /auth/login`.
3. Click **Authorize** and log in with your username and password.
4. Try each calculation endpoint in turn, including `modulus` and `exponentiation`.
5. Send bad input (`{"type": "modulus", "inputs": [10, 0]}`) and confirm a `422`, then `{"type": "exponentiation", "inputs": [-8, 0.5]}` and confirm a `400`.
6. Call `GET /calculations` without authorizing and confirm a `401`.

## Running the Tests

> The test setup **drops and recreates all tables**. Use the dedicated test database below, never one that holds data you need.

```bash
# 1. Start Postgres (init-db.sh also creates fastapi_test_db)
docker compose up -d db

# 2. Install dependencies and the Playwright browser
pip install -r requirements.txt
playwright install --with-deps chromium

# 3. Point the tests at the test database
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_test_db

# 4. Run each group
python -m pytest tests/unit -v
python -m pytest tests/integration --run-slow -v
python -m pytest tests/e2e -v

# Or everything at once
python -m pytest --run-slow -v
```

Useful options: `-s` shows the server output during E2E runs, and `--preserve-db` keeps the tables after the run. A coverage report is printed in the terminal and written to `htmlcov/`.

| Suite | Location | What it covers |
|---|---|---|
| Unit | `tests/unit/` | Arithmetic functions, including modulus and exponentiation |
| Integration | `tests/integration/` | Models and factory, schemas, auth, JWT and Redis helpers, in-process app routes, and the BREAD API |
| E2E (Playwright) | `tests/e2e/` | Login and registration, and BREAD and the new operations in a real browser |

**Positive scenarios:** every operation type, browsing only your own calculations, reading, editing and recomputing, and deleting without affecting other data.

**Negative scenarios:** invalid numbers and operations blocked by the browser, the same bad input sent directly to the API and rejected by the server, division and modulus by zero, exponentiation domain errors, unauthorized requests (`401`), and one user trying to read, edit, or delete another user's calculation (`404`).

**Coverage note:** the API and E2E tests talk to a uvicorn subprocess, which coverage cannot see. `tests/integration/test_main_app.py` exercises `app/main.py` in-process with `TestClient` so those routes count toward coverage.

## CI/CD Pipeline

The workflow in `.github/workflows/test.yml` runs on every push and pull request to `main` or `master`:

1. **test:** starts a Postgres service, installs dependencies and Chromium, then runs the unit, integration, and Playwright E2E tests.
2. **security:** builds the Docker image and scans it with Trivy for critical and high vulnerabilities.
3. **deploy:** on a push to `main` or `master`, after the tests and scan pass, builds the image and pushes it to Docker Hub tagged `latest` and with the commit SHA.

Required repository secrets: `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`.

## Running the Docker Hub Image

The container needs a Postgres database, so run both on the same network:

```bash
docker network create calc-net
docker run -d --name calc-db --network calc-net \
  -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=fastapi_db postgres:17

# wait a few seconds for Postgres to start, then:
docker run --rm -p 8000:8000 --network calc-net \
  -e DATABASE_URL=postgresql://postgres:postgres@calc-db:5432/fastapi_db \
  <dockerhub-username>/<repository-name>:latest
```

Open http://localhost:8000. Clean up with:

```bash
docker stop calc-db && docker rm calc-db && docker network rm calc-net
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `duplicate base class TimeoutError` or a 500 on register | The old `aioredis` package does not work on Python 3.11+. This project uses `redis` (`app/auth/redis.py`). |
| `playwright install` fails on a new Ubuntu runner | Use `playwright>=1.61` and run `playwright install --with-deps chromium`. |
| `unhashable type: 'dict'` on page load | Use `templates.TemplateResponse(request, "page.html")`, with `request` as the first argument. |
| `asyncio.run() cannot be called from a running event loop` in tests | Playwright keeps a loop running for the session. The async JWT and Redis tests run each coroutine in a worker thread. |
| `ModuleNotFoundError: fastapi` | Activate the virtual environment and reinstall from `requirements.txt`. Use `python -m pytest`. |
| Tests fail with a database error | Confirm Postgres is running (`docker compose up -d db`) and `DATABASE_URL` points at the test database. |

## Screenshots

### BREAD operations and the new operations in the browser
![Dashboard](screenshots/dashboard.png)
![View calculation](screenshots/view.png)
![Edit calculation](screenshots/edit.png)

### Test coverage report
![Coverage](screenshots/coverage.png)

### GitHub Actions workflow (successful run)
![GitHub Actions](screenshots/github-actions.png)

### Docker Hub deployment
![Docker Hub](screenshots/docker-hub.png)

## Reflection

See [REFLECTION.md](REFLECTION.md).