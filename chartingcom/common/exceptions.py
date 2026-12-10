"""The exceptions of every Charting SDK. None of them carries the request's credentials or signature
headers."""

from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class RateLimit:
    """The quota window a response reports (X-RateLimit-* headers)."""

    limit: int
    remaining: int
    reset_at: int

    @classmethod
    def from_headers(cls, headers: httpx.Headers) -> "RateLimit | None":
        try:
            return cls(
                int(headers["X-RateLimit-Limit"]),
                int(headers["X-RateLimit-Remaining"]),
                int(headers["X-RateLimit-Reset"]),
            )
        except (KeyError, ValueError):
            return None


class ChartingError(Exception):
    """The base of every exception the SDK raises."""


class ApiError(ChartingError):
    """The gateway answered with the contract's ErrorResponse: the request was refused."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        rate_limit: RateLimit | None = None,
        retry_after: int | None = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.rate_limit = rate_limit
        self.retry_after = retry_after
        super().__init__(f"{status_code} {code}: {message}")


class InvalidRequestError(ApiError):
    """400: the request does not satisfy the contract (`invalid_argument`), or asks for more data
    than one response serves (`too_much_data`)."""


class AuthenticationError(ApiError):
    """401: the API key, or the request's signature or timestamp, was not accepted."""


class PermissionDeniedError(ApiError):
    """403: the key lacks the API's scope, or the operation or the data is refused to it."""


class NotFoundError(ApiError):
    """404: what the request names does not exist or is not served."""


class RateLimitError(ApiError):
    """429: the quota window is spent or the account has too many requests in flight;
    `retry_after` says when to retry."""


class ServerError(ApiError):
    """5xx: the gateway or a service behind it is unavailable or failed (`unavailable`,
    `bad_gateway`, `deadline_exceeded`)."""


class TransportError(ChartingError):
    """No answer came from the gateway: the connection failed or timed out."""


class CommandOutcomeUnknownError(TransportError):
    """A command (a request that changes state) may or may not have been accepted: the connection
    broke or timed out after it was sent, or the gateway could not say (5xx). `idempotency_key` is
    the request's Idempotency-Key, if it had one: repeat the command only with it and the same
    body."""

    def __init__(self, message: str, idempotency_key: str | None = None) -> None:
        self.idempotency_key = idempotency_key
        super().__init__(message)


class ResponseValidationError(ChartingError):
    """A successful response did not match the SDK's model: the gateway is newer than the SDK.
    A command that got it was accepted."""

    def __init__(self, status_code: int, body: bytes, cause: Exception) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(f"{status_code} response does not match the SDK's model: {cause}")


class StreamError(ChartingError):
    """A stream ended or could not be opened."""

    def __init__(self, message: str, code: str | None = None, status_code: int | None = None) -> None:
        self.code = code
        self.status_code = status_code
        super().__init__(message)
