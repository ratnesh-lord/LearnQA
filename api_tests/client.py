"""Thin API client. Tests talk to this, not to `requests` directly,
so base URL, timeouts and headers live in one place."""
import os

import requests

BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")


class ApiClient:
    def __init__(self, base_url: str = BASE_URL, timeout: float = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json; charset=UTF-8"})

    def get(self, path, **kw):
        return self.session.get(f"{self.base_url}{path}", timeout=self.timeout, **kw)

    def post(self, path, json=None, **kw):
        return self.session.post(f"{self.base_url}{path}", json=json, timeout=self.timeout, **kw)

    def put(self, path, json=None, **kw):
        return self.session.put(f"{self.base_url}{path}", json=json, timeout=self.timeout, **kw)

    def patch(self, path, json=None, **kw):
        return self.session.patch(f"{self.base_url}{path}", json=json, timeout=self.timeout, **kw)

    def delete(self, path, **kw):
        return self.session.delete(f"{self.base_url}{path}", timeout=self.timeout, **kw)
