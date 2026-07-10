"""FastAPI application entrypoint."""

from fastapi import FastAPI

from app import __version__
from app.logging_config import configure_logging
from app.routers import health, subscriptions

configure_logging()

app = FastAPI(
    title="NovaStream Billing Service",
    version=__version__,
    description="Payments, subscription lifecycle, and renewal notifications.",
)

app.include_router(health.router)
app.include_router(subscriptions.router)
