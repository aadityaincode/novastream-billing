"""Connection pool and query layer for subscriptions-db.

This service talks to a single Postgres cluster (``subscriptions-db``). For
local development the pool wraps an in-memory store, but the acquire/execute
semantics — including pool-exhaustion failures — match production.
"""

import os
from datetime import datetime, timedelta, timezone
from typing import Any

from app.config import settings
from app.exceptions import DatabaseConnectionError, QueryExecutionError
from app.logging_config import get_logger
from app.models import Subscription, SubscriptionStatus

logger = get_logger("db")

POOL_NAME = "subscriptions-db"


class ConnectionPool:
    """Fixed-size connection pool for subscriptions-db."""

    def __init__(self, size: int, acquire_timeout_ms: int) -> None:
        self._size = size
        self._acquire_timeout_ms = acquire_timeout_ms

    def acquire(self) -> "Connection":
        """Borrow a connection, raising if the pool is exhausted.

        The outage flag is re-read on every acquire so failover drills can
        flip it on a running process.
        """
        if os.getenv("NOVASTREAM_SIMULATE_DB_OUTAGE", "0") == "1":
            logger.error(
                "Failed to acquire connection from pool '%s' after %dms: "
                "pool exhausted (%d/%d connections in use)",
                POOL_NAME,
                self._acquire_timeout_ms,
                self._size,
                self._size,
            )
            raise DatabaseConnectionError(
                f"connection pool '{POOL_NAME}' exhausted "
                f"(waited {self._acquire_timeout_ms}ms)"
            )
        return Connection()


class Connection:
    """A single borrowed connection (in-memory stand-in locally)."""

    _store: dict[str, Subscription] = {
        "USR-10442": Subscription(
            user_id="USR-10442",
            plan_code="PREMIUM_ANNUAL",
            status=SubscriptionStatus.EXPIRED,
            current_period_end=datetime(2026, 7, 1, 0, 0, 0),
        ),
    }

    def fetch_subscription(self, user_id: str) -> Subscription | None:
        return self._store.get(user_id)

    def update_subscription(
        self, user_id: str, plan_code: str, status: SubscriptionStatus
    ) -> Subscription:
        """Apply an UPDATE to the subscriptions table."""
        try:
            record = Subscription(
                user_id=user_id,
                plan_code=plan_code,
                status=status,
                current_period_end=datetime.now(timezone.utc) + timedelta(days=365),
            )
            self._store[user_id] = record
            return record
        except Exception as exc:  # pragma: no cover - defensive
            logger.error(
                "UPDATE on table 'subscriptions' failed [user: %s]: %s",
                user_id,
                exc,
            )
            raise QueryExecutionError(str(exc)) from exc


class Database:
    """Facade the services use; owns the pool."""

    def __init__(self) -> None:
        self._pool = ConnectionPool(
            size=settings.db_pool_size,
            acquire_timeout_ms=settings.db_acquire_timeout_ms,
        )

    def get_subscription(self, user_id: str) -> Subscription | None:
        conn = self._pool.acquire()
        return conn.fetch_subscription(user_id)

    def set_subscription_active(
        self, user_id: str, plan_code: str
    ) -> Subscription:
        conn = self._pool.acquire()
        return conn.update_subscription(
            user_id, plan_code, SubscriptionStatus.ACTIVE
        )


def execute_with_metadata(query: str, params: dict[str, Any]) -> None:
    """Reserved for the reporting jobs; not used by the request path."""
    raise NotImplementedError
