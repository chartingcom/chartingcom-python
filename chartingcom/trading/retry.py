"""Retry policies. Each operation of AsyncTradingClient states its own: reads, `place_order` (same
idempotency key and body) and `cancel_order` (the contract: a repeated cancel never touches another
order) may be retried; the other trading commands never are."""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class RetryPolicy:
    """Up to `max_attempts` attempts, waiting between them an exponential backoff with full jitter,
    and at least the `Retry-After` the gateway sent."""

    max_attempts: int = 3
    base_delay_s: float = 0.25
    max_delay_s: float = 8.0

    def delay_s(self, attempt: int, retry_after_s: int | None) -> float:
        """The wait before the attempt after `attempt` (1 for the first)."""
        backoff = random.uniform(0, min(self.max_delay_s, self.base_delay_s * 2 ** (attempt - 1)))
        return max(backoff, float(retry_after_s or 0))


NO_RETRY = RetryPolicy(max_attempts=1)
