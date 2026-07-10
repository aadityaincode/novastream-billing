"""Exception hierarchy for the billing service."""


class NovaStreamError(Exception):
    """Base class for all billing-service errors."""


class PaymentDeclinedError(NovaStreamError):
    """The payment gateway declined the charge (insufficient funds, etc.)."""


class PaymentGatewayTimeoutError(NovaStreamError):
    """The payment gateway did not respond within the SLA window."""


class DatabaseConnectionError(NovaStreamError):
    """Could not acquire a connection from the subscriptions-db pool."""


class QueryExecutionError(NovaStreamError):
    """A statement failed while executing against subscriptions-db."""


class NotificationDispatchError(NovaStreamError):
    """The SMTP relay rejected or dropped an outbound message."""
