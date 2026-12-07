import logging
import time

from sqlalchemy import text

from app.agent.llm import client
from app.database import ro_engine

log = logging.getLogger("health")

CACHE_SECONDS = 30
_cache = {"time": 0.0, "result": None}


def _check_oracle() -> bool:
    try:
        with ro_engine.connect() as conn:
            conn.execute(text("SELECT 1 FROM dual"))
        return True
    except Exception as e:
        log.warning("oracle check failed: %s", e)
        return False


def _check_groq() -> bool:
    try:
        # lists available models: needs a valid key and a network path,
        # but doesn't spend any tokens
        client.with_options(timeout=5.0, max_retries=0).models.list()
        return True
    except Exception as e:
        log.warning("groq check failed: %s", e)
        return False


def check_health() -> float | None | dict[str, bool]:
    now = time.monotonic()
    if _cache["result"] and now - _cache["time"] < CACHE_SECONDS:
        return _cache["result"]

    result = {"oracle": _check_oracle(), "groq": _check_groq()}
    result["status"] = "ok" if all(result.values()) else "degraded"

    _cache.update(time=now, result=result)
    return result
