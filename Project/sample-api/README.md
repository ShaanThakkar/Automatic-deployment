# Sample To-Do API

A tiny Python API (FastAPI) with tests, made for learning CI/CD with GitHub Actions.

## What's inside

```
sample-api/
├── app/main.py                 # the API (To-Do list, kept in memory)
├── tests/test_main.py          # 10 pytest tests
├── requirements.txt            # packages the app needs to run
├── requirements-dev.txt        # + packages for testing/linting
├── Dockerfile                  # packages the app into a container
├── .github/workflows/ci.yml    # GitHub Actions: lint + test + docker build
└── GUIDE.md                    # step-by-step: from this folder to auto-deploy
```

## Endpoints

| Method | Path            | What it does          |
|--------|-----------------|-----------------------|
| GET    | `/`             | Hello message         |
| GET    | `/health`       | Health check          |
| GET    | `/todos`        | List all todos        |
| POST   | `/todos`        | Create a todo         |
| GET    | `/todos/{id}`   | Get one todo          |
| PUT    | `/todos/{id}`   | Update a todo         |
| DELETE | `/todos/{id}`   | Delete a todo         |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

pytest -v                          # run the tests
ruff check .                       # run the linter
uvicorn app.main:app --reload      # start the API on http://127.0.0.1:8000
```

Open http://127.0.0.1:8000/docs for an interactive page where you can try every endpoint.

## Docker

```bash
docker build -t sample-api .
docker run -p 8000:8000 sample-api
```

Next: read **GUIDE.md**.
