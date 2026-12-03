# LinkedIn launch post

## Primary version

**I built an AI copilot that turns customer emails into draft Odoo quotations — but it is not allowed to confirm an order.**

Sales teams often spend their day copying product names, quantities, and customer details from inboxes into an ERP.

So I built a practical AI automation project with Odoo:

📧 Customer enquiry comes in
🧠 AI extracts products, quantities, customer details, and delivery city
🔎 Deterministic code validates the result and matches the Odoo catalog
📝 A draft quotation is created only if every check passes
🙋 Anything uncertain goes to human review

The most important design decision: **the LLM never receives Odoo credentials and cannot call Odoo directly.**

The model returns structured data. Application code controls the business rules, prices, product matching, and Odoo integration.

If a product is unknown, the customer is new, or a match is ambiguous, the system stops. It does not guess and it does not create a partial quotation.

**Stack:**
• Python + FastAPI + Pydantic
• Odoo 18 XML-RPC
• LLM structured extraction
• n8n workflow orchestration
• Docker Compose + PostgreSQL
• Pytest

The repository includes:
✅ Zero-cost demo mode
✅ Browser UI and REST API
✅ Importable n8n workflow
✅ Sample products, customers, and emails
✅ Draft-only Odoo adapter
✅ Audit logging and automated safety tests
✅ Full setup and security documentation

My biggest takeaway: useful business AI is not just a prompt. It is validation, permissions, failure states, observability, and a clear human approval boundary.

The code is here: [GITHUB REPOSITORY LINK]

I’d love your feedback — especially from people working with Odoo, ERP automation, or AI agents in production.

#Odoo #AIAutomation #ERP #Python #n8n #FastAPI #LLM #OpenSource #BuildInPublic

---

## Short version

**New project: AI Email-to-Quotation Copilot for Odoo.**

It reads a customer enquiry, extracts products and quantities, matches them to the catalog, and creates a **draft-only** Odoo quotation.

Unknown customer? Unknown product? Ambiguous match? → Human review. No guessing.

The LLM cannot call Odoo or confirm orders. Deterministic code controls prices, validation, and every side effect.

Built with Python, FastAPI, Odoo XML-RPC, n8n, Docker, and Pytest. Includes a zero-cost demo mode and full tests.

GitHub: [GITHUB REPOSITORY LINK]

What would you add next: Gmail/Microsoft 365 intake, a review dashboard, or pricelist support?

#Odoo #AI #Automation #Python #n8n #ERP

---

## Suggested carousel outline

1. **AI + Odoo: Email → Draft Quotation**
2. The manual copy/paste problem
3. Architecture diagram from `docs/architecture.svg`
4. Happy-path screenshot with product matches and subtotal
5. Human-review screenshot for an unknown product
6. The safety boundary: no credentials to the LLM, no `action_confirm`
7. Stack and repository link

## Posting checklist

- [ ] Replace `[GITHUB REPOSITORY LINK]` with the public repository URL.
- [ ] Add a 60–90 second demo video or 3–5 screenshots.
- [ ] Verify no credentials, real customers, or private email content are visible.
- [ ] Publish the repository before posting.
- [ ] Pin the post to your profile for launch week.
- [ ] Reply to early comments with a specific technical detail or roadmap question.
