import time
import logging
import random

import httpx


logger = logging.getLogger(__name__)


RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504
}

def request_with_retry(
    url: str,
    params: dict,
    timeout: float = 15.0,
    max_attempts: int = 3,
    base_delay: float = 1.0
):

    if max_attempts < 1:
        raise ValueError(
            "At least one attempt is required"
        )

    if base_delay < 0:
        raise ValueError(
            "Base delay cannot be negative"
        )

    for attempt in range(max_attempts):

        retry_after = 0.0

        try:

            response = httpx.get(
                url,
                params=params,
                timeout=timeout
            )

            response.raise_for_status()

            return response

        except httpx.HTTPStatusError as error:

            status = error.response.status_code

            if status not in RETRYABLE_STATUS_CODES:
                raise

            if attempt == max_attempts - 1:
                raise

            retry_header = error.response.headers.get(
                "Retry-After", ""
            )

            if retry_header.isdigit():
                retry_after = float(retry_header)

            logger.warning(
                "HTTP request failed: status=%s attempt=%s",
                status,
                attempt + 1
            )

        except httpx.TransportError as error:

            if attempt == max_attempts - 1:
                raise

            logger.warning(
                "Network request failed: error=%s attempt=%s",
                type(error).__name__,
                attempt + 1
            )

        delay = base_delay * (2 ** attempt)

        jitter = random.uniform(0, 0.25)

        delay = max(delay + jitter, retry_after)

        if delay > 30:
            raise httpx.RequestError(
                "Required retry delay exceeds retry budget"
            )

        logger.info(
            "Retrying request in %.2f seconds",
            delay
        )

        time.sleep(delay)