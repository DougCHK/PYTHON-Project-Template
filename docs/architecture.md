# Architecture

## Layer Overview

```
┌────────────────────────────────────────────┐
│              Entry Point (main.py)         │
├────────────────────────────────────────────┤
│  API layer  (src/api/)  — routes, handlers │
├────────────────────────────────────────────┤
│  Domain     (src/models/) — entities, repos│
├────────────────────────────────────────────┤
│  Utils      (src/utils/) — pure helpers    │
├────────────────────────────────────────────┤
│  Core       (src/core/)  — config, logging │
└────────────────────────────────────────────┘
```

## Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| Settings | Pydantic `BaseSettings` | Env-var + `.env` support, validation, IDE autocomplete |
| Logging | `structlog` | Structured JSON in prod, pretty console in dev |
| Validation | Pydantic v2 models | Fast, typed, composable |
| Tests | pytest | Industry standard; fixtures, parameterisation, plugins |
| Linting | ruff | Replaces flake8 + isort; 10-100× faster |
| Formatting | black | Zero-config, deterministic |
| Type checking | mypy (strict) | Catches bugs at development time |

## Adding a New Feature

1. Define domain types in `src/models/`.
2. Add business logic to `src/core/` or a new sub-package.
3. Expose it via `src/api/`.
4. Write unit tests in `tests/unit/` and integration tests in `tests/integration/`.
5. Update `README.md` if the public interface changes.
