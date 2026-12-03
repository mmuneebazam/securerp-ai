# Two-minute demo script

## Goal

Show the business value and the safety boundary in under two minutes.

## Recording flow

### 0:00–0:15 — Problem

> “Sales teams lose time copying customer enquiries into Odoo. I built an AI copilot that prepares a draft quotation, but it cannot confirm or send an order.”

Show the repository title and architecture diagram.

### 0:15–0:45 — Happy path

1. Open http://localhost:8000.
2. Show the preloaded email requesting chairs, desks, and lamps.
3. Select **Create draft quotation**.
4. Point out customer match, extraction confidence, product-match confidence, quantities, and subtotal.
5. Show the generated `S-DEMO-01001` draft.

> “Every product was matched against the catalog. Prices came from the catalog, not from the AI.”

### 0:45–1:10 — Human review

1. Replace the email with the contents of `samples/review_email.txt`.
2. Run the workflow.
3. Show `needs_review`, the unmatched product, and the missing customer match.
4. Explain that no quotation was created and no partial order slipped through.

> “The safest automation is not the one that guesses most often. It is the one that knows when to stop.”

### 1:10–1:35 — Odoo and n8n

1. Show the n8n workflow branches: `draft_created` and `needs_review`.
2. If connected to staging Odoo, open the generated quotation and show its draft state.
3. Briefly show `app/odoo_client.py` and point out that no confirmation method exists.

### 1:35–2:00 — Close

> “The stack is Python, FastAPI, Pydantic, Odoo XML-RPC, Docker, and n8n. It includes tests, audit logs, sample data, and a zero-cost demo mode. The repository is linked below. Feedback and contributions are welcome.”

## Recording checklist

- [ ] Use sample data only; no real customer information or credentials.
- [ ] Close password managers and unrelated browser tabs.
- [ ] Zoom the browser to 110–125% for readability.
- [ ] Reset `data/quotes.json` before recording for a predictable quote number.
- [ ] Show one successful draft and one review outcome.
- [ ] Keep the final video under two minutes.
- [ ] Add captions and a link to the repository.
