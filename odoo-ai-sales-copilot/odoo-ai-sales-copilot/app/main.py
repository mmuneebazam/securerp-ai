"""Run the browser demo: python -m app.main"""

import uvicorn

from app.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.web:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
    )
