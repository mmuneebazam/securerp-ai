from __future__ import annotations

import json
from pathlib import Path

from app.config import BASE_DIR


def test_n8n_workflow_is_valid_and_draft_only():
    path = BASE_DIR / "workflows" / "email-to-quotation.json"
    workflow = json.loads(path.read_text(encoding="utf-8"))
    serialized = json.dumps(workflow)

    assert workflow["name"] == "AI Email to Draft Odoo Quotation"
    assert "/api/quotations/draft" in serialized
    assert "action_confirm" not in serialized
    assert "draft_created" in serialized
    assert "needs_review" not in serialized or "Human review required" in serialized


def test_env_example_contains_no_real_key():
    content = (BASE_DIR / ".env.example").read_text(encoding="utf-8")

    assert "LLM_API_KEY=\n" in content
    assert "ODOO_API_KEY=\n" in content
    assert "sk-" not in content


def test_readme_and_linkedin_assets_exist():
    assert (BASE_DIR / "README.md").exists()
    assert (BASE_DIR / "docs" / "LINKEDIN_POST.md").exists()
