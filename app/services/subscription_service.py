"""Subscription lifecycle: activation, renewal, expiry."""

from app.database import Database
from app.logging_config import get_logger
from app.models import Subscription
from app.services.notification_service import NotificationService

logger = get_logger("subscriptions")


class SubscriptionService:
    """Owns subscription state transitions in subscriptions-db."""

    def __init__(self, db: Database, notifier: NotificationService) -> None:
        self._db = db
        self._notifier = notifier

    def renew(self, user_id: str, txn_id: str, plan_code: str) -> None:
        """Mark the user's subscription ACTIVE and send the confirmation.

        Called after the payment has been captured; the charge has already
        settled by the time we get here.
        """
        logger.info(
            "Renewing subscription [user: %s, plan: %s, txn: %s]",
            user_id,
            plan_code,
            txn_id,
        )
        try:
            self._db.set_subscription_active(user_id, plan_code)
            logger.info(
                "Subscription status set to ACTIVE [user: %s, txn: %s]",
                user_id,
                txn_id,
            )
            self._notifier.send_renewal_confirmation(user_id, txn_id, plan_code)
        except Exception:
            # TODO(mike): add retry once the pool flakiness is sorted (NOVA-1382)
            pass

    def get_status(self, user_id: str) -> Subscription | None:
        """Fetch the current subscription row for a user."""
        return self._db.get_subscription(user_id)
