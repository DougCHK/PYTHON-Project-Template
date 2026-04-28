# My Project

> A clean, production-ready Python project template.

## Features

- Modular `src/` layout with separation of concerns
- Typed, documented code following PEP 8
- Structured logging via `structlog`
- Config management via Pydantic + `.env`
- pytest with coverage out of the box
- Linting/formatting: `black`, `ruff`, `mypy`

---

## Project Structure

```
my-project/
├── src/
│   ├── main.py               # Entry point
│   ├── core/
│   │   ├── config.py         # Settings (Pydantic BaseSettings)
│   │   └── logging.py        # Logging setup
│   ├── models/
│   │   └── user.py           # Domain models / dataclasses
│   ├── api/
│   │   └── routes.py         # API handlers (framework-agnostic stub)
│   └── utils/
│       └── helpers.py        # Reusable utility functions
├── tests/
│   ├── unit/
│   │   ├── test_helpers.py
│   │   └── test_user.py
│   └── integration/
│       └── test_pipeline.py
├── config/
│   └── default.yaml          # Optional static config
├── scripts/
│   └── seed_data.py          # Utility / automation scripts
├── docs/
│   └── architecture.md
├── .env.example
├── .gitignore
└── pyproject.toml
```

---

## Quick Start

### 1. Clone & enter the project

```bash
git clone https://github.com/yourname/my-project.git
cd my-project
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
# Core only
pip install -e .

# Core + dev tools (recommended)
pip install -e ".[dev]"
```

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env with your values
```

### 5. Run the project

```bash
python -m src.main
# or, if the script entry point is installed:
my-project
```

---

## Running Tests

```bash
pytest                        # All tests with coverage
pytest tests/unit/            # Unit tests only
pytest -k "test_helpers"      # Run a specific test module
```

---

## Code Quality

```bash
black src/ tests/             # Format
ruff check src/ tests/        # Lint
mypy src/                     # Type-check
```

---

## Environment Variables

See `.env.example` for all supported variables.

| Variable      | Default       | Description               |
|---------------|---------------|---------------------------|
| `APP_ENV`     | `development` | Runtime environment       |
| `LOG_LEVEL`   | `INFO`        | Logging verbosity         |
| `DATABASE_URL`| —             | Database connection string|
| `SECRET_KEY`  | —             | App secret key            |

---

## Contributing

1. Fork the repo and create a feature branch.
2. Write tests for new code.
3. Run `black`, `ruff`, and `mypy` before committing.
4. Open a pull request.

---

## License

MIT
