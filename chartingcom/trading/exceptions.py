"""The SDK's exceptions, shared by every Charting SDK. None of them carries the request's credentials
or signature headers."""

from chartingcom.common.exceptions import (
    ApiError,
    AuthenticationError,
    ChartingError,
    CommandOutcomeUnknownError,
    InvalidRequestError,
    NotFoundError,
    PermissionDeniedError,
    RateLimit,
    RateLimitError,
    ResponseValidationError,
    ServerError,
    StreamError,
    TransportError,
)

__all__ = [
    "ApiError",
    "AuthenticationError",
    "ChartingError",
    "CommandOutcomeUnknownError",
    "InvalidRequestError",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimit",
    "RateLimitError",
    "ResponseValidationError",
    "ServerError",
    "StreamError",
    "TransportError",
]
