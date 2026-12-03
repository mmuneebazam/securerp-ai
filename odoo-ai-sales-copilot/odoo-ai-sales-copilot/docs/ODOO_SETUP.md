# Odoo setup guide

This guide connects the copilot to a fresh Odoo 18 instance. Use a staging database first.

## 1. Start the stack

```bash
cp .env.example .env
docker compose up --build -d db odoo
```

Open http://localhost:8069 and create a database. Remember the database name, admin email, and password.

> For production, replace the development PostgreSQL password, terminate TLS at a trusted proxy, restrict network access, and use managed backups. The supplied Compose file is a development environment.

## 2. Install and configure Sales

1. In Odoo, open **Apps**.
2. Install **Sales** (`sale_management`). Invoicing/Inventory are optional.
3. Open **Sales → Products → Products** and create the products from `samples/products.json`.
4. Set each product's **Internal Reference** to the sample SKU, for example `CHAIR-ERG-01`.
5. Set **Sales Price**, currency, and sales taxes according to your business.
6. Ensure **Can be Sold** is enabled.
7. Add the sample customers under **Sales → Orders → Customers**, or use your own customers and update the sample email.

The adapter reads up to 2,000 active, sellable products. Larger catalogs should be paginated and indexed before production use.

## 3. Create a least-privilege integration user

1. Create a dedicated user such as `ai_integration`.
2. Grant only the access needed to read contacts/products and create draft quotations.
3. Do not use the Odoo administrator account.
4. Generate an API key from the user's account security settings.
5. Store it only in `.env`, a secret manager, or your deployment platform.

Depending on Odoo edition and installed modules, access groups may need adjustment. Test against a copy of the database and verify the user cannot confirm sales orders.

## 4. Configure the application

```dotenv
APP_MODE=odoo
ODOO_URL=http://odoo:8069
ODOO_DB=your_database_name
ODOO_USERNAME=ai_integration
ODOO_API_KEY=your_api_key
LLM_API_KEY=your_llm_key
```

Start everything:

```bash
docker compose up --build -d
```

Check health:

```bash
curl http://localhost:8000/health
```

Expected:

```json
{
  "status": "ok",
  "mode": "odoo",
  "extractor": "llm",
  "auto_confirm": false
}
```

## 5. Run an end-to-end test

1. Open the copilot at http://localhost:8000.
2. Load the sample email.
3. Ensure the email and customer name match an existing Odoo contact.
4. Select **Create draft quotation**.
5. Follow **Open in Odoo**.
6. Verify:
   - The quotation is in draft/quotation state.
   - Customer, products, quantities, and prices are correct.
   - The internal note contains the extraction confidence and delivery city.
7. Send or confirm it manually only after review.

## 6. Production notes

The MVP's catalog matching is intentionally simple. Before production:

- Add per-customer pricelists, taxes, units of measure, and fiscal positions.
- Add idempotency keyed by mailbox and message ID.
- Store source-message references without retaining unnecessary personal data.
- Add pagination and a search index for large product catalogs.
- Add retries with backoff and a dead-letter queue.
- Run n8n and Odoo with persistent, backed-up volumes.
- Restrict who can access the UI and audit logs.
- Evaluate extraction and matching against a representative labeled dataset.
- Keep human approval even if accuracy improves.

## Troubleshooting

| Symptom | Check |
|---|---|
| `Odoo authentication failed` | Database, username, API key, and whether the user is active |
| No customer match | Exact email or exact contact name; auto-creation is disabled |
| Product is unmatched | Sellable/active flags, SKU, product name, and `MATCH_THRESHOLD` |
| UI says offline heuristic | `LLM_API_KEY` is empty or the app was not restarted |
| App cannot reach Odoo | Inside Compose use `http://odoo:8069`, not `localhost` |
| Odoo returned a state error | Review the quotation directly; do not bypass the state check |
