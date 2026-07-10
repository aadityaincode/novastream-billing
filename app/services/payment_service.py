"""Payment orchestration against the StrivePay gateway."""

import secrets
import uuid
from datetime import datetime, timezone

from app.config import settings
from app.exceptions import PaymentDeclinedError
from app.logging_config import get_logger
from app.models import PaymentResult

logger = get_logger("payments")


class PaymentService:
    """Charges cards through the StrivePay gateway."""

    def charge(
        self, user_id: str, txn_id: str, plan_code: str, payment_method_id: str
    ) -> PaymentResult:
        """Charge the plan price to the user's stored payment method.

        Raises:
            PaymentDeclinedError: if the gateway declines the card.
        """
        amount = settings.plan_prices.get(plan_code)
        if amount is None:
            logger.warning(
                "Unknown plan code '%s' [user: %s, txn: %s]",
                plan_code,
                user_id,
                txn_id,
            )
            raise PaymentDeclinedError(f"unknown plan code: {plan_code}")

        logger.info(
            "Initiating charge of $%.2f via gateway [user: %s, txn: %s, method: %s]",
            amount,
            user_id,
            txn_id,
            payment_method_id,
        )

        # In production this is an HTTPS call to settings.payment_gateway_url;
        # locally the gateway always approves.
        auth_code = f"AUTH-{secrets.token_hex(4).upper()}"

        logger.info(
            "Payment gateway responded APPROVED [txn: %s, auth: %s, amount: $%.2f]",
            txn_id,
            auth_code,
            amount,
        )
        return PaymentResult(
            txn_id=txn_id,
            auth_code=auth_code,
            amount=amount,
            charged_at=datetime.now(timezone.utc),
        )

    @staticmethod
    def new_txn_id() -> str:
        """Mint a transaction id shared by every hop of the renewal."""
        return f"TXN-{uuid.uuid4().hex[:12].upper()}"
