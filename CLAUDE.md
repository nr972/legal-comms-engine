# CLAUDE.md — Legal Communications Template Engine

## Project Summary

A template engine that generates common legal communications (breach/cure notices, privacy incident notifications, contract award/rejection letters, vendor termination letters, legal hold notices, regulatory inquiry responses, board/executive legal updates) from structured inputs. Outputs Word (.docx) format. Includes an audit log of all generated communications with search/filter. Optional Claude AI integration (BYOK) for tone and jurisdiction customization.

Part of the Legal Quant portfolio. **MIT License.** The copyright line in the LICENSE file must read: `Copyright (c) 2026 Noam Raz and Pleasant Secret Labs`.

## Architecture

- **Pattern:** API-first — FastAPI backend handles all logic; Streamlit is a thin HTTP client that calls the API via httpx
- **Backend:** Python 3.11+, FastAPI
- **Database:** SQLAlchemy ORM with SQLite (designed for PostgreSQL migration)
- **Validation:** Pydantic v2
- **Document generation:** docxtpl (Jinja2 templates in Word)
- **AI integration:** Anthropic API (Claude) — BYOK, key passed as X-Anthropic-Key header, never persisted
- **Frontend:** Streamlit
- **Testing:** pytest (74 tests)
- **Deployment:** Docker + Railway

## Directory Structure

```
legal-comms-engine/
├── api/
│   ├── main.py               # App entrypoint, CORS, lifespan, router registration
│   ├── config.py              # pydantic-settings (env vars, paths)
│   ├── database.py            # SQLAlchemy engine, SessionLocal, Base
│   ├── dependencies.py        # get_db, get_anthropic_key
│   ├── routers/
│   │   ├── templates.py       # GET /templates, GET /templates/{type}/schema
│   │   ├── communications.py  # POST /communications/generate, GET /{id}/download
│   │   ├── logs.py            # GET /communications (list+filter), PATCH status
│   │   └── claude.py          # POST /claude/enhance
│   ├── models/
│   │   └── communication.py   # CommunicationLog ORM model
│   ├── schemas/
│   │   ├── communication_types.py  # All 7 Pydantic schemas + enum + registry
│   │   ├── requests.py        # GenerateRequest, EnhanceRequest
│   │   ├── responses.py       # GenerateResponse, LogEntry, etc.
│   │   └── filters.py         # SearchFilters
│   └── services/
│       ├── generator.py       # Orchestration: validate -> sanitize -> render -> save -> log
│       ├── template_engine.py # docxtpl rendering + Jinja2 injection sanitization
│       ├── claude_service.py  # Anthropic SDK wrapper (transient client per request)
│       └── file_service.py    # Safe path resolution + traversal prevention
├── lce_frontend/
│   ├── app.py                 # Main entry + sidebar navigation
│   ├── utils.py               # APIClient HTTP wrapper
│   └── pages/
│       ├── generate.py        # Dynamic form from JSON Schema + Claude enhance + download
│       ├── log.py             # Communication log table + search/filter
│       └── settings.py        # API key input (session-only)
├── templates/                 # 7 .docx template files with Jinja2 placeholders
├── scripts/
│   └── create_templates.py    # Programmatic template creation
├── generated/                 # Output dir (gitignored)
├── data/sample/               # Synthetic sample inputs (sample_inputs.json)
├── tests/
│   ├── conftest.py            # Fixtures: test client, in-memory DB (StaticPool), temp dirs
│   ├── test_api/              # API integration tests
│   ├── test_services/         # Service unit tests + security tests
│   └── test_schemas/          # Schema validation tests
├── start.sh / start.bat       # One-command launch
├── Dockerfile + docker-compose.yml
├── Dockerfile.railway + railway.json + railway_start.sh
├── pyproject.toml
├── LICENSE
└── README.md
```

## Key Commands

```bash
# Install dependencies
pip install -e ".[dev]"

# Create docx templates (first time only)
python scripts/create_templates.py

# Run API server
uvicorn api.main:app --reload --port 8000

# Run frontend
streamlit run lce_frontend/app.py --server.port 8501

# Run tests
pytest

# Run both (what start.sh does)
./start.sh
```

## Communication Type Registry

All 7 types are defined in `api/schemas/communication_types.py` via a dict-based registry. Adding a new type = 3 touches:

1. Add a Pydantic schema class in `communication_types.py`
2. Add an entry to `COMMUNICATION_TYPE_REGISTRY` dict
3. Create a .docx template in `templates/`

No router, frontend, or database changes needed.

## Communication Types & Required Fields

1. **Breach/Cure Notice:** counterparty, breach_description, cure_period, remediation_steps
2. **Privacy Incident Notification:** affected_individuals_count, data_types, jurisdiction, timeline, remediation_steps
3. **Contract Award/Rejection Letter:** counterparty, contract_type, decision (award/reject), decision_rationale
4. **Vendor Termination Letter:** vendor_name, contract_reference, termination_reason, effective_date, transition_requirements
5. **Legal Hold Notice:** matter_name, scope, custodian_instructions
6. **Regulatory Inquiry Response:** authority, inquiry_reference, response_deadline, subject_matter
7. **Board/Executive Legal Update:** reporting_period, key_matters, risk_items

## Coding Standards

- Type hints on all function signatures
- Pydantic v2 models for all request/response schemas
- SQLAlchemy ORM (not raw SQL) for all database operations
- All user-facing inputs validated through Pydantic before use
- Sanitize template variable values to prevent Jinja2 injection in generated documents
- Use pathlib for file path handling — never construct paths via string concatenation
- Store generated files in `generated/` directory only; validate output paths stay within it
- API returns structured error responses (not stack traces)
- No secrets in code — use environment variables via pydantic-settings
- Claude API key (X-Anthropic-Key header) never logged, never persisted, transient client per request
- Tests use fixtures and isolated in-memory databases (StaticPool for SQLite thread safety)

## Security Considerations

- Input validation on all API endpoints via Pydantic
- Path traversal prevention: all paths `.resolve()`d then checked with `.is_relative_to()`
- Template injection prevention: strip `{{ }}`, `{% %}`, `{# #}` from user values before docxtpl rendering
- CORS configured to allowed origins only (default: localhost:8501)
- No PII in database — log stores metadata only, not document content
- Generated files served with Content-Disposition: attachment headers
- Output filenames generated server-side (UUID + timestamp), never from user input
- API key security: never logged, never in DB, never in error responses
