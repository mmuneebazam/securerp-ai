# Security and responsible-use notes

## Security posture

This MVP is designed for demonstrations and staging environments. It is not a finished multi-tenant SaaS product.

### Controls included

- **No autonomous confirmation:** the Odoo adapter never calls `action_confirm`.
- **No model-controlled tools:** the LLM returns JSON; application code controls all side effects.
- **Schema validation:** Pydantic rejects malformed structures and non-positive quantities.
- **Grounded pricing:** prices come from the product catalog, never from extracted email text.
- **No partial quote:** one unknown or ambiguous item stops quotation creation.
- **Unique customer requirement:** no match or multiple matches means review.
- **Draft-state verification:** the created Odoo record is read back and checked.
- **Secret externalization:** `.env` is ignored and `.env.example` contains placeholders only.
- **Audit metadata:** requests, outcomes, match counts, and quotation IDs are logged.

### Threats still requiring production work

**Prompt injection.** The prompt tells the model to treat email content as untrusted data, and tests cover instruction-like text. This is not a complete defense. Deterministic controls are the actual security boundary.

**Data privacy.** Customer emails may contain personal or confidential information. Review your LLM provider's retention, regional processing, and data-use terms. Minimize data, redact where possible, and define a retention policy.

**Authentication and authorization.** The demo UI/API has no user login. Put it behind authenticated access before exposing it beyond localhost.

**CSRF/CORS/rate limiting.** A production deployment should add appropriate request controls, abuse protection, and payload-size limits.

**Idempotency.** Retried emails can create duplicate drafts. Production needs a unique mailbox/message key and a durable processing record.

**Odoo permissions.** Use a dedicated integration user with minimum permissions. Verify its rights in your exact Odoo edition and configuration.

**Transport security.** Use HTTPS for Odoo, n8n, the LLM provider, and the application. Do not expose development services directly to the internet.

**Audit integrity.** Local JSONL logs are useful for demos but are not tamper-evident. Production should use centralized, access-controlled logging.

## Safe operating rules

1. Start with a sandbox Odoo database.
2. Keep human review for every generated quotation.
3. Never add `action_confirm` to the automated path.
4. Never allow extracted text to set prices, discounts, or arbitrary Odoo fields.
5. Rotate any credential that appears in a screenshot, log, commit, or issue.
6. Review generated output before sending anything to a customer.

## Reporting a vulnerability

For this portfolio project, open a private security advisory on GitHub rather than publishing exploit details in a public issue. Replace this section with your preferred security contact before accepting production users.
