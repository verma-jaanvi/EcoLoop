"""API Client for Streamlit Backend Communication."""
import httpx
from typing import Any, Dict, Optional

class APIClient:
    """Wrapper for synchronous API calls to the FastAPI backend."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Perform a GET request to the backend."""
        try:
            with httpx.Client() as client:
                response = client.get(f"{self.base_url}/{endpoint.lstrip('/')}", params=params, timeout=5.0)
                response.raise_for_status()
                return response.json()
        except httpx.RequestError:
            return None
        except httpx.HTTPStatusError:
            return None

    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Perform a POST request to the backend."""
        try:
            with httpx.Client() as client:
                response = client.post(f"{self.base_url}/{endpoint.lstrip('/')}", json=data, timeout=5.0)
                response.raise_for_status()
                return response.json()
        except httpx.RequestError:
            return None
        except httpx.HTTPStatusError:
            return None
