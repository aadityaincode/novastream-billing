"""Environment-backed configuration.

Every tunable lives here so ops can override behaviour per environment
without a code change. Defaults mirror the staging cluster.
"""

import os
from dataclasses import dataclass, field


def _plan_prices() -> dict[str, float]:
    return {
        "BASIC_MONTHLY": 9.99,
        "STANDARD_MONTHLY": 15.49,
        "PREMIUM_MONTHLY": 22.99,
        "PREMIUM_ANNUAL": 50.00,
    }


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the billing service."""

    payment_gateway_url: str = os.getenv(
        "PAYMENT_GATEWAY_URL", "https://gateway.strivepay.io/v2/charge"
    )
    db_pool_size: int = int(os.getenv("DB_POOL_SIZE", "10"))
    db_acquire_timeout_ms: int = int(os.getenv("DB_ACQUIRE_TIMEOUT_MS", "5000"))
    smtp_relay_host: str = os.getenv(
        "SMTP_RELAY_HOST", "smtp-relay.internal.novastream.io"
    )
    plan_prices: dict[str, float] = field(default_factory=_plan_prices)


settings = Settings()
