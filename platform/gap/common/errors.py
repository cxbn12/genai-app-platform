"""Typed error hierarchy.

Every error carries a stable ``error_type`` (logged as the ``error_type`` field) and a
``retryable`` flag so retry/fallback policy is decided from the type, not from messages.
"""


class GapError(Exception):
    error_type = "gap_error"
    retryable = False


# --- model gateway -------------------------------------------------------------------
class ModelProviderError(GapError):
    """Upstream model returned a 5xx or an unusable response."""

    error_type = "model_provider_error"
    retryable = True


class ModelTimeoutError(ModelProviderError):
    error_type = "model_timeout"


class RateLimitedError(ModelProviderError):
    error_type = "rate_limited"


class FallbackExhaustedError(GapError):
    """Every model in the fallback chain failed."""

    error_type = "fallback_exhausted"


class DataRoutingError(GapError):
    """No permitted model exists for the request's data classification."""

    error_type = "data_routing_denied"


class BudgetExceededError(GapError):
    error_type = "budget_exceeded"


# --- tools, policy, output ----------------------------------------------------------
class ToolError(GapError):
    error_type = "tool_error"

    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable


class ToolNotPermittedError(GapError):
    """An agent tried to call a tool outside its allow-list or a write tool directly."""

    error_type = "tool_not_permitted"


class PolicyDeniedError(GapError):
    error_type = "policy_denied"


class SchemaViolationError(GapError):
    """Model output failed structured-output validation."""

    error_type = "schema_violation"
    retryable = True  # one retry with the validation error, then escalate (plan §6.8)
