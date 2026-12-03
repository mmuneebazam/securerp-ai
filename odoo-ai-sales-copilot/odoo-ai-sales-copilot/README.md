# AI Email-to-Quotation Copilot for Odoo

**Turn a customer enquiry into a reviewable Odoo draft quotation — without giving AI permission to confirm orders.**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Odoo](https://img.shields.io/badge/Odoo-18-714B67)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)
![n8n](https://img.shields.io/badge/n8n-workflow-EA4B71)
![License](https://img.shields.io/badge/License-MIT-green)

![Architecture](docs/architecture.svg)

![Draft quotation created from a customer email](docs/images/demo-happy-path.png)

## The business problem

Sales teams repeatedly copy information from emails into their ERP:

1. Read the enquiry and identify the requested products.
2. Search for the customer and every catalog item.
3. Check quantities and resolve ambiguous wording.
4. Create a quotation, then ask another person to review it.

That work is slow and error-prone. Fully autonomous order confirmation is also risky: a model can misunderstand a product, miss a quantity, or treat malicious email text as an instruction.

## The safe automation

This project extracts structured data from an email, validates it against an Odoo-style catalog, and creates a **draft quotation only when every check passes**. Unknown customers, unknown products, missing quantities, low extraction confidence, and ambiguous matches are routed to human review.

```text
Customer email
    ↓
Structured AI extraction (or offline demo parser)
    ↓
Pydantic validation → customer lookup → explainable product matching
    ↓
 All checks pass? ── no ──→ Human review; no quotation created
    │ yes
    ↓
Odoo sale.order.create() → DRAFT quotation
    ↓
Salesperson reviews, edits, sends, and confirms manually
```

**There is intentionally no `action_confirm` call anywhere in the Odoo adapter.**

## Features

- **LLM extraction** through an OpenAI-compatible API with JSON output.
- **Zero-cost offline extractor** for deterministic demos and tests.
- **Odoo 18 XML-RPC adapter** using a dedicated API key.
- **Draft-only behavior:** no autonomous sending or order confirmation.
- **Explainable product matching:** exact SKU, aliases, and fuzzy scores.
- **Human review gates:** no partial quotations when any item is uncertain.
- **Customer matching:** existing customers only by default.
- **Stock warnings:** low inventory is surfaced to the reviewer.
- **Audit log:** decision metadata is written as JSON Lines.
- **FastAPI + browser UI + CLI + n8n workflow.**
- **Docker Compose:** application, Odoo, PostgreSQL, and optional n8n.
- **Automated tests:** extraction, matching, workflow safety, API, and Odoo calls.

## Quick start: local demo

The demo needs no API key, Odoo instance, or Docker.

```bash
git clone https://github.com/YOUR_USERNAME/odoo-ai-sales-copilot.git
cd odoo-ai-sales-copilot

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # Windows: copy .env.example .env
uvicorn app.web:app --reload --port 8000
```

Open **http://localhost:8000**. A sample enquiry is loaded automatically. Select **Create draft quotation**.

You can also run the CLI:

```bash
python -m app.cli samples/customer_email.txt
python -m app.cli samples/review_email.txt --json
```

The second command exits with status `2` because the request needs human review; it does not create a partial quotation.

## Run the tests

```bash
pytest -q
```

The tests use temporary quote and audit stores. They do not contact an LLM or Odoo instance.

## Enable LLM extraction

The deterministic parser is intentionally limited. For realistic extraction, configure an OpenAI-compatible provider:

```dotenv
LLM_API_KEY=your_key_here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

Restart the app. `/health` should report `"extractor": "llm"`. The prompt instructs the model to extract only explicit facts and treat email content as untrusted data. Pydantic still validates every response before any Odoo operation.

## Run with Docker and Odoo

```bash
cp .env.example .env
docker compose up --build -d
```

Services:

| Service | URL | Purpose |
|---|---|---|
| Copilot UI/API | http://localhost:8000 | Email processing and draft preview |
| Odoo | http://localhost:8069 | ERP and draft quotations |
| n8n (optional profile) | http://localhost:5678 | Workflow orchestration |

For Odoo setup, Sales configuration, product import, API-key creation, and switching `APP_MODE=odoo`, follow **[docs/ODOO_SETUP.md](docs/ODOO_SETUP.md)**.

To include n8n:

```bash
docker compose --profile automation up -d
```

Import `workflows/email-to-quotation.json` into n8n. The supplied workflow calls the same guarded service and separates `draft_created` from human-review outcomes.

## API

### Health

```bash
curl http://localhost:8000/health
```

```json
{
  "status": "ok",
  "mode": "demo",
  "extractor": "offline-heuristic",
  "auto_confirm": false
}
```

### Create a draft

```bash
curl -X POST http://localhost:8000/api/quotations/draft \
  -H 'Content-Type: application/json' \
  -d '{"email_text":"Please quote 2 ergonomic office chairs. Email: ayesha@example.com"}'
```

Interactive OpenAPI documentation is available at `/docs`.

## Safety model

- The LLM never receives Odoo credentials and never calls Odoo directly.
- The model returns data only; deterministic application code makes decisions.
- Unknown or ambiguous matches stop the entire quotation.
- Customer auto-creation is disabled in the MVP.
- Product prices come from the catalog, not from the email or model.
- The Odoo adapter creates a `sale.order` in its default draft state.
- A post-create read verifies that Odoo returned `draft` or `sent`.
- The adapter exposes no method for `action_confirm`.
- Audit entries contain decision metadata rather than credentials.

Read **[docs/SECURITY.md](docs/SECURITY.md)** before using real business data.

## Project structure

```text
app/
  extractor.py       LLM and offline extraction
  catalog.py         Explainable customer-independent product matching
  odoo_client.py     Demo gateway and draft-only Odoo XML-RPC adapter
  service.py         Validation gates, orchestration, and audit events
  web.py             FastAPI endpoints
  static/index.html  Browser demo
samples/             Sample customers, products, and enquiries
workflows/           Importable n8n workflow
tests/               Offline automated test suite
docs/                Architecture, setup, security, LinkedIn assets
```

## Roadmap

- [ ] Gmail/Microsoft 365 trigger with idempotency keys
- [ ] Review UI with side-by-side email, extraction, and catalog matches
- [ ] Product synonym management in Odoo
- [ ] Configurable tax, pricelist, units of measure, and quotation templates
- [ ] Optional customer creation with approval
- [ ] Duplicate-email detection and retry-safe processing
- [ ] Evaluation dataset with extraction and matching accuracy reports
- [ ] Role-based approval and signed audit events

## Portfolio demo script

See **[docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)** for a two-minute recording flow.

## License

MIT — see [LICENSE](LICENSE).

---

Built as a practical example of **AI automation + Odoo**, with the model kept behind deterministic business controls.
