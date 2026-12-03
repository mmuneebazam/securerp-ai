"""Reset local demo outputs for a clean recording or screenshot."""

from __future__ import annotations

from app.config import settings


def main() -> None:
    for path in (settings.quote_store, settings.audit_log):
        if path.exists():
            path.unlink()
            print(f"Removed {path}")
        else:
            print(f"Already clean: {path}")


if __name__ == "__main__":
    main()
