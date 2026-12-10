"""The SDKs' HTTP transport: one authenticated httpx.AsyncClient per SDK client, and the single
request method every REST operation goes through."""

import asyncio
from collections.abc import Mapping, Sequence

import httpx
from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from .auth import HeadersAuth, RequestAuth
from .exceptions import (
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
    TransportError,
)
from .retry import RetryPolicy

# A query parameter's value; a sequence is sent as the parameter repeated.
QueryValue = str | Sequence[str]

# httpx errors raised before the request left the client: it cannot have reached the gateway.
_NOT_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)

_ERRORS_BY_STATUS: dict[int, type[ApiError]] = {
    400: InvalidRequestError,
    401: AuthenticationError,
    403: PermissionDeniedError,
    404: NotFoundError,
    429: RateLimitError,
}

# Failures another attempt may not repeat: rate limits, 5xx and lost connections. A refused
# request (400, 401, 403, 404) fails the same way again.
_RETRYABLE = (RateLimitError, ServerError, TransportError)


class _ErrorBody(BaseModel):
    code: str
    message: str


class _ErrorResponse(BaseModel):
    """`{"error": {"code", "message"}}`: the error response of every Charting API."""

    error: _ErrorBody


class Transport:
    def __init__(
        self,
        base_url: str,
        auth: RequestAuth,
        timeout_s: float,
        http_transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url,
            auth=HeadersAuth(auth),
            timeout=timeout_s,
            transport=http_transport,
        )
        self.rate_limit: RateLimit | None = None

    async def aclose(self) -> None:
        await self._client.aclose()

    async def request[T: BaseModel](
        self,
        method: str,
        path: str,
        response_model: type[T],
        *,
        retry: RetryPolicy,
        command: bool,
        body: BaseModel | None = None,
        params: Mapping[str, QueryValue] | None = None,
        headers: dict[str, str] | None = None,
    ) -> T:
        """Sends the request, retrying under `retry`. The body is serialized once, so every attempt
        sends the same bytes and headers (an Idempotency-Key among them), each authenticated anew. A
        `command` whose outcome stays uncertain raises CommandOutcomeUnknownError."""
        content = None if body is None else body.model_dump_json(by_alias=True, exclude_none=True).encode()
        request_headers = dict(headers or {})
        if content is not None:
            request_headers["Content-Type"] = "application/json"
        query = None if params is None else {name: _query_value(value) for name, value in params.items()}
        attempt = 0
        while True:
            attempt += 1
            retry_after_s: int | None = None
            error: ChartingError
            try:
                response = await self._client.request(
                    method, path, content=content, params=query, headers=request_headers
                )
            except _NOT_SENT as cause:
                error = TransportError(f"{method} {path} was not sent: {cause!r}")
            except httpx.TransportError as cause:
                error = TransportError(f"{method} {path} got no answer: {cause!r}")
                if command:
                    error = CommandOutcomeUnknownError(str(error), request_headers.get("Idempotency-Key"))
            else:
                rate_limit = RateLimit.from_headers(response.headers)
                if rate_limit is not None:
                    self.rate_limit = rate_limit
                if response.is_success:
                    return _parsed(response, response_model)
                error = _api_error(response, rate_limit)
                retry_after_s = error.retry_after
            if attempt >= retry.max_attempts or not isinstance(error, _RETRYABLE):
                raise _final(error, command, request_headers.get("Idempotency-Key"))
            await asyncio.sleep(retry.delay_s(attempt, retry_after_s))


def _query_value(value: QueryValue) -> str | list[str]:
    return value if isinstance(value, str) else list(value)


def _parsed[T: BaseModel](response: httpx.Response, response_model: type[T]) -> T:
    try:
        return response_model.model_validate_json(response.content)
    except PydanticValidationError as cause:
        raise ResponseValidationError(response.status_code, response.content, cause) from cause


def _api_error(response: httpx.Response, rate_limit: RateLimit | None) -> ApiError:
    try:
        error = _ErrorResponse.model_validate_json(response.content).error
        code, message = error.code, error.message
    except PydanticValidationError:
        code, message = "unknown", response.text
    retry_after = response.headers.get("Retry-After")
    error_type = _ERRORS_BY_STATUS.get(response.status_code)
    if error_type is None:
        error_type = ServerError if response.status_code >= 500 else ApiError
    return error_type(
        response.status_code,
        code,
        message,
        rate_limit,
        int(retry_after) if retry_after and retry_after.isdigit() else None,
    )


def _final(error: ChartingError, command: bool, idempotency_key: str | None) -> ChartingError:
    """The error to raise: a command's 5xx leaves its outcome uncertain."""
    if command and isinstance(error, ServerError):
        message = f"the gateway could not say whether the command ran: {error}"
        uncertain = CommandOutcomeUnknownError(message, idempotency_key)
        uncertain.__cause__ = error
        return uncertain
    return error
