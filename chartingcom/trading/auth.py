"""Request signing, as the API checks it ("Signing requests" in the API's documentation).

The signed message is timestamp + API key + receive window + payload. The payload is the raw query
string of a GET or of a stream handshake, and the raw body of a POST, exactly as sent. The method
and the path are not signed.
"""

import time
from collections.abc import Callable, Generator

import httpx
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key

DEFAULT_RECV_WINDOW_MS = 5000

# The API key's Ed25519 private key: the key itself, or its unencrypted PEM text
# ("-----BEGIN PRIVATE KEY-----", PKCS#8), as a str or bytes.
PrivateKey = Ed25519PrivateKey | str | bytes


def now_ms() -> int:
    return time.time_ns() // 1_000_000


def load_private_key(private_key: PrivateKey) -> Ed25519PrivateKey:
    """The Ed25519 key of `private_key`. Errors never quote the key."""
    if isinstance(private_key, Ed25519PrivateKey):
        return private_key
    pem = private_key.encode() if isinstance(private_key, str) else private_key
    try:
        key = load_pem_private_key(pem, password=None)
    except (ValueError, TypeError, UnsupportedAlgorithm):
        raise ValueError(
            "private_key: expected an unencrypted PEM private key (-----BEGIN PRIVATE KEY-----)"
        ) from None
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError(f"private_key: expected an Ed25519 key, got {type(key).__name__}")
    return key


class Signer:
    """An API key of type publicKey, and the Ed25519 private key its requests are signed with."""

    def __init__(
        self,
        api_key: str,
        private_key: PrivateKey,
        recv_window_ms: int = DEFAULT_RECV_WINDOW_MS,
        clock: Callable[[], int] = now_ms,
    ) -> None:
        self.api_key = api_key
        self._private_key = load_private_key(private_key)
        self._recv_window_ms = recv_window_ms
        self._clock = clock

    def __repr__(self) -> str:
        return f"Signer(api_key={self.api_key!r})"

    def headers(self, payload: bytes) -> dict[str, str]:
        """The signature headers of a request whose payload is `payload`, signed now."""
        return sign_headers(self.api_key, self._private_key, payload, self._clock(), self._recv_window_ms)


def sign_headers(
    api_key: str,
    private_key: PrivateKey,
    payload: bytes,
    timestamp_ms: int,
    recv_window_ms: int | str = DEFAULT_RECV_WINDOW_MS,
) -> dict[str, str]:
    """The signature headers of a request whose payload is `payload`."""
    timestamp = str(timestamp_ms)
    window = str(recv_window_ms)
    message = timestamp.encode() + api_key.encode() + window.encode() + payload
    return {
        "X-API-KEY": api_key,
        "X-API-TIMESTAMP": timestamp,
        "X-API-RECV-WINDOW": window,
        "X-API-SIGNATURE": load_private_key(private_key).sign(message).hex(),
    }


class SigningAuth(httpx.Auth):
    """Signs every request of an httpx client, each attempt with a fresh timestamp."""

    requires_request_body = True

    def __init__(self, signer: Signer) -> None:
        self._signer = signer

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response, None]:
        payload = request.content if request.method == "POST" else request.url.query
        request.headers.update(self._signer.headers(payload))
        yield request
