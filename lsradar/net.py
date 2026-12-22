"""HTTP client with retries and polite pacing."""
from __future__ import annotations

import logging
import time

import httpx

log = logging.getLogger(__name__)

USER_AGENT = "ls-consumer-radar/0.1 (personal research project; github.com)"


class Http:
    def __init__(self, timeout: float = 30.0, pause: float = 0.5):
        self.client = httpx.Client(timeout=timeout, headers={"User-Agent": USER_AGENT}, follow_redirects=True)
        self.pause = pause

    def request(self, method: str, url: str, tries: int = 3, **kw) -> httpx.Response:
        last: Exception | None = None
        for attempt in range(tries):
            try:
                resp = self.client.request(method, url, **kw)
                if resp.status_code in (429, 500, 502, 503, 504):
                    raise httpx.HTTPStatusError(f"{resp.status_code}", request=resp.request, response=resp)
                resp.raise_for_status()
                time.sleep(self.pause)
                return resp
            except (httpx.HTTPError,) as e:  # network errors and retryable statuses
                last = e
                status = getattr(getattr(e, "response", None), "status_code", None)
                if status and status not in (429, 500, 502, 503, 504):
                    break  # 4xx other than 429 won't fix itself
                wait = 2 ** attempt * 2
                log.warning("%s %s failed (%s); retrying in %ss", method, url.split("?")[0], e, wait)
                time.sleep(wait)
        assert last is not None
        raise last

    def get_json(self, url: str, **kw):
        return self.request("GET", url, **kw).json()

    def post_json(self, url: str, **kw):
        return self.request("POST", url, **kw).json()

    def get_text(self, url: str, **kw) -> str:
        return self.request("GET", url, **kw).text
