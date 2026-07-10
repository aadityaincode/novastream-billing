"""Subscription endpoints: renewal and status lookup."""

from fastapi import APIRouter, HTTPException

from app.database import Database
from app.exceptions import PaymentDeclinedError
from app.logging_config import get_logger
from app.models import RenewalRequest, RenewalResponse, Subscription
from app.services.notification_service import NotificationService
from app.services.payment_service import PaymentService
from app.services.subscription_service import SubscriptionService

logger = get_logger("api")

router = APIRouter(prefix="/api/v1/subscriptions", tags=["subscriptions"])

_db = Database()
_payments = PaymentService()
_notifier = NotificationService()
_subscriptions = SubscriptionService(db=_db, notifier=_notifier)


@router.post("/renew", response_model=RenewalResponse)
def renew_subscription(body: RenewalRequest) -> RenewalResponse:
    """Charge the user's card and reactivate their plan.

    Flow: capture payment via PaymentService, then hand off to
    SubscriptionService to flip the plan ACTIVE and queue the confirmation
    email.
    """
    txn_id = PaymentService.new_txn_id()
    logger.info(
        "Renewal request received [user: %s, plan: %s, txn: %s]",
        body.user_id,
        body.plan_code,
        txn_id,
    )

    try:
        _payments.charge(
            user_id=body.user_id,
            txn_id=txn_id,
            plan_code=body.plan_code,
            payment_method_id=body.payment_method_id,
        )
    except PaymentDeclinedError as exc:
        logger.warning(
            "Renewal aborted, payment declined [user: %s, txn: %s]: %s",
            body.user_id,
            txn_id,
            exc,
        )
        _notifier.send_payment_failed(body.user_id, txn_id)
        raise HTTPException(status_code=402, detail=str(exc)) from exc

    _subscriptions.renew(body.user_id, txn_id, body.plan_code)

    logger.info(
        "Renewal request completed with status 200 [user: %s, txn: %s]",
        body.user_id,
        txn_id,
    )
    return RenewalResponse(
        status="success",
        txn_id=txn_id,
        message="Subscription renewed successfully.",
    )


@router.get("/{user_id}", response_model=Subscription)
def get_subscription(user_id: str) -> Subscription:
    """Return the user's current subscription row."""
    record = _subscriptions.get_status(user_id)
    if record is None:
        raise HTTPException(status_code=404, detail="subscription not found")
    return record
