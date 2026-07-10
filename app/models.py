"""Request/response and domain models."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class SubscriptionStatus(str, Enum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"
    PAST_DUE = "PAST_DUE"


class RenewalRequest(BaseModel):
    """Body of ``POST /api/v1/subscriptions/renew``."""

    user_id: str = Field(..., examples=["USR-10442"])
    plan_code: str = Field(..., examples=["PREMIUM_ANNUAL"])
    payment_method_id: str = Field(..., examples=["PM-88123"])


class RenewalResponse(BaseModel):
    """Returned to the client after a renewal attempt."""

    status: str
    txn_id: str
    message: str


class PaymentResult(BaseModel):
    """Outcome of a gateway charge."""

    txn_id: str
    auth_code: str
    amount: float
    currency: str = "USD"
    charged_at: datetime


class Subscription(BaseModel):
    """A user's subscription row as stored in subscriptions-db."""

    user_id: str
    plan_code: str
    status: SubscriptionStatus
    current_period_end: datetime
