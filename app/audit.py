import json
import logging
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

_logger = logging.getLogger("audit")
_logger.setLevel(logging.INFO)
_logger.propagate = False          # keep these lines out of uvicorn's console output

if not _logger.handlers:
    handler = RotatingFileHandler(
        LOG_DIR / "audit.log",
        maxBytes=5_000_000,        # start a new file at 5 MB
        backupCount=5,             # keep the last 5 old files, delete older ones
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter("%(message)s"))
    _logger.addHandler(handler)


def audit(event: str, **fields):
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **fields,
    }
    _logger.info(json.dumps(record, default=str))