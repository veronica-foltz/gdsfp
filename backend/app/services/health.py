import time

from app.core.config import settings

from app.services.world_bank import (
    get_cache_stats
)


START_TIME = time.monotonic()


def get_uptime() -> float:

    return round(
        time.monotonic() - START_TIME,
        2
    )


def check_liveness() -> dict:

    return {
        "status": "healthy",
        "service": "gdsfp",
        "version": settings.app_version
    }


def check_readiness() -> dict:

    checks = {
        "configuration": False,
        "cache": False
    }

    checks["configuration"] = (
        settings.api_timeout > 0
        and settings.max_workers > 0
        and settings.cache_ttl > 0
    )

    try:

        cache_stats = get_cache_stats()

        checks["cache"] = (
            cache_stats["max_size"] > 0
        )

    except Exception:

        checks["cache"] = False

    ready = all(checks.values())

    return {
        "status": (
            "ready" if ready else "not_ready"
        ),
        "checks": checks
    }


def get_application_diagnostics() -> dict:

    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "uptime_seconds": get_uptime(),
        "cache": get_cache_stats(),
        "configuration": {
            "api_timeout": settings.api_timeout,
            "api_max_attempts": settings.api_max_attempts,
            "max_workers": settings.max_workers,
            "max_request_size": settings.max_request_size
        }
    }