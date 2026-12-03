# Publish to GitHub

The project is ready to initialize as a Git repository. Replace the example repository name and username as needed.

## Option A: GitHub CLI

Install and authenticate [GitHub CLI](https://cli.github.com/), then run from the project root:

```bash
git init
git add .
git commit -m "feat: launch AI email-to-quotation copilot"
git branch -M main
gh repo create odoo-ai-sales-copilot --public --source=. --remote=origin --push
```

## Option B: Git + GitHub website

1. Create an empty **public** repository named `odoo-ai-sales-copilot`.
2. Do not initialize it with a README, `.gitignore`, or license because this project already contains them.
3. Run:

```bash
git init
git add .
git commit -m "feat: launch AI email-to-quotation copilot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/odoo-ai-sales-copilot.git
git push -u origin main
```

## Before pushing

```bash
pytest -q
git status --short
git diff --cached --stat
```

Confirm that none of these appear:

- `.env`
- API keys, passwords, tokens, or session cookies
- `data/quotes.json` or `data/audit.jsonl`
- Real customer emails or personal information
- Virtual environments or cache directories

The included `.gitignore` covers the normal runtime files, but always inspect the staged changes.

## Recommended repository settings

- **Description:** AI email-to-draft-quotation copilot for Odoo with human approval.
- **Topics:** `odoo`, `ai-automation`, `llm`, `fastapi`, `n8n`, `erp`, `python`, `human-in-the-loop`
- Enable Issues and Discussions.
- Add branch protection after the first push if collaborating.
- Add social preview using a clean architecture or UI screenshot.
- Create a `v0.1.0` release after the demo is recorded.

## After publishing

1. Replace `YOUR_USERNAME` in README clone instructions.
2. Replace `[GITHUB REPOSITORY LINK]` in `docs/LINKEDIN_POST.md`.
3. Add the real repository URL and demo video to the LinkedIn post.
4. Verify the repository renders correctly while logged out.
5. Confirm GitHub Actions or your chosen CI passes.
