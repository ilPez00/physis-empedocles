"""Thin physis client — registers reduced primitives into the shared physis
coherence graph so every machine writes to ONE memory (cross-domain recall +
dream). Stdlib-only (urllib), flag-gated, and fail-soft: if physis is disabled
or unreachable the calls become no-ops, so the machine still runs standalone.

physis HTTP API (default http://127.0.0.1:19876, override via PHYSIS_API_URL):
  POST /api/v1/coherence/register  {"input": <text>}
  GET  /api/v1/query               ?q=<text>&max=<n>
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request


class PhysisClient:
    def __init__(self, enabled=True, url=None, prefix="", timeout=2.0):
        self.enabled = enabled
        self.url = (url or os.environ.get("PHYSIS_API_URL", "http://127.0.0.1:19876")).rstrip("/")
        self.prefix = prefix
        self.timeout = timeout
        self._warned = False

    def _warn_once(self, err):
        if not self._warned:
            print(f"[physis] unreachable ({err}); running with local memory only")
            self._warned = True

    def register(self, text):
        """Register one reduced primitive as a coherence node. Returns the node
        id (str) on success, else None. Never raises."""
        if not self.enabled:
            return None
        payload = f"{self.prefix}: {text}" if self.prefix else text
        body = json.dumps({"input": payload}).encode()
        req = urllib.request.Request(
            f"{self.url}/api/v1/coherence/register",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read() or b"{}")
                return data.get("id") or data.get("node_id") or "ok"
        except (urllib.error.URLError, OSError, ValueError) as e:
            self._warn_once(e)
            return None

    def query(self, q, max_results=10):
        """Recall related nodes across ALL machines. Returns a list (possibly
        empty). Never raises."""
        if not self.enabled:
            return []
        qs = urllib.parse.urlencode({"q": q, "max": max_results})
        try:
            with urllib.request.urlopen(f"{self.url}/api/v1/query?{qs}", timeout=self.timeout) as resp:
                data = json.loads(resp.read() or b"{}")
                return data.get("results", data if isinstance(data, list) else [])
        except (urllib.error.URLError, OSError, ValueError) as e:
            self._warn_once(e)
            return []
