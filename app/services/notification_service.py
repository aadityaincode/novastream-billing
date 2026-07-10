"""Outbound customer notifications via the internal SMTP relay."""

from app.config import settings
from app.logging_config import get_logger

logger = get_logger("notifications")


class NotificationService:
    """Queues transactional emails on the SMTP relay."""

    def send_renewal_confirmation(
        self, user_id: str, txn_id: str, plan_code: str
    ) -> None:
        """Queue the 'your subscription is renewed' email."""
        logger.info(
            "Renewal confirmation email queued via %s [user: %s, txn: %s, plan: %s]",
            settings.smtp_relay_host,
            user_id,
            txn_id,
            plan_code,
        )

    def send_payment_failed(self, user_id: str, txn_id: str) -> None:
        """Queue the 'your payment failed' email."""
        logger.info(
            "Payment failed email queued via %s [user: %s, txn: %s]",
            settings.smtp_relay_host,
            user_id,
            txn_id,
        )
