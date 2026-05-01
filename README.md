# To-Do List API

A RESTful API for managing to-do items with JWT authentication, priorities, and categories. Built with FastAPI and PostgreSQL.

## Tech Stack

- **Python 3.10+** / **FastAPI** — web framework with auto-generated docs
- **PostgreSQL 15+** — primary database
- **SQLAlchemy 2.0** — ORM
- **Alembic** — database migrations
- **JWT (python-jose)** + **bcrypt** — authentication & password hashing
- **Pydantic v2** — request/response validation

## Project Structure

```
todo-api/
├── app/
│   ├── main.py           # FastAPI app, middleware, routers
│   ├── config.py         # Settings from environment variables
│   ├── database.py       # SQLAlchemy engine & session
│   ├── models/           # SQLAlchemy ORM models
│   │   ├── user.py
│   │   └── task.py
│   ├── schemas/          # Pydantic request/response schemas
│   │   ├── user.py
│   │   └── task.py
│   ├── api/
│   │   ├── deps.py       # Shared dependencies (auth)
│   │   └── routes/
│   │       ├── auth.py   # POST /auth/register, POST /auth/login
│   │       └── tasks.py  # CRUD /tasks
│   └── core/
│       └── security.py   # JWT & bcrypt helpers
├── tests/
│   ├── conftest.py       # pytest fixtures (SQLite in-memory)
│   ├── test_auth.py
│   └── test_tasks.py
├── alembic/              # Database migration scripts
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── pytest.ini
```

## Quick Start (Docker)

```bash
cp .env.example .env
# Edit .env with a strong SECRET_KEY

docker-compose up --build
```

The API will be available at http://localhost:8000.  
Interactive docs: http://localhost:8000/docs

## Local Development

### 1. Prerequisites

- Python 3.10+
- PostgreSQL 15+

### 2. Set up virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit DATABASE_URL and SECRET_KEY
```

### 4. Run database migrations

```bash
alembic upgrade head
```

### 5. Start the server

```bash
uvicorn app.main:app --reload
```

## API Endpoints

### Authentication

| Method | Path             | Description              |
|--------|------------------|--------------------------|
| POST   | /auth/register   | Register a new user      |
| POST   | /auth/login      | Login and receive JWT    |

### Tasks (require `Authorization: Bearer <token>`)

| Method | Path              | Description                          |
|--------|-------------------|--------------------------------------|
| GET    | /tasks            | List tasks (paginate, filter, search)|
| GET    | /tasks/{id}       | Get a single task                    |
| POST   | /tasks            | Create a task                        |
| PUT    | /tasks/{id}       | Update a task                        |
| DELETE | /tasks/{id}       | Delete a task                        |

#### GET /tasks Query Parameters

| Parameter | Type   | Default | Description                              |
|-----------|--------|---------|------------------------------------------|
| page      | int    | 1       | Page number                              |
| limit     | int    | 10      | Items per page (max 100)                 |
| status    | string | —       | Filter: `Pending`, `In Progress`, `Completed` |
| priority  | string | —       | Filter: `Low`, `Medium`, `High`, `Urgent` |
| category  | string | —       | Filter by category name                  |
| search    | string | —       | Search in title and description          |

## Environment Variables

| Variable           | Default                                        | Description                    |
|--------------------|------------------------------------------------|--------------------------------|
| DATABASE_URL       | postgresql://postgres:password@localhost/todolist | PostgreSQL connection string |
| SECRET_KEY         | *(required)*                                   | JWT signing key                |
| JWT_ALGORITHM      | HS256                                          | JWT algorithm                  |
| JWT_EXPIRE_MINUTES | 60                                             | Token lifetime in minutes      |
| DEBUG              | False                                          | Enable debug mode              |
| ALLOWED_HOSTS      | localhost,127.0.0.1                            | Comma-separated CORS origins   |

## Testing

```bash
# Run all tests with coverage
python -m pytest tests/

# Run without coverage report
python -m pytest tests/ --no-cov -v
```

Tests use an SQLite in-memory database — no PostgreSQL required for testing.

## Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "describe change"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```
