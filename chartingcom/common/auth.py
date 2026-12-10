"""How a request is authenticated: each API gives its credentials as headers computed from the
request's payload: a signature of it, or the API key alone (ApiKeyAuth)."""

from collections.abc import Generator
from typing import Protocol

import httpx


class RequestAuth(Protocol):
    """The authentication headers of one request. `payload` is the raw query string of a GET or of
    a stream handshake, and the raw body of a POST, exactly as sent."""

    def headers(self, payload: bytes) -> dict[str, str]:
        raise NotImplementedError


class ApiKeyAuth:
    """An API key sent as it is, in the `x-api-key` header."""

    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("api_key: expected the API key, got an empty string")
        self._api_key = api_key

    def __repr__(self) -> str:
        return "ApiKeyAuth(api_key=<hidden>)"

    def headers(self, payload: bytes) -> dict[str, str]:
        return {"x-api-key": self._api_key}


class HeadersAuth(httpx.Auth):
    """Adds the headers of a RequestAuth to every request of an httpx client, each attempt anew."""

    requires_request_body = True

    def __init__(self, auth: RequestAuth) -> None:
        self._auth = auth

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response, None]:
        payload = request.content if request.method == "POST" else request.url.query
        request.headers.update(self._auth.headers(payload))
        yield request
