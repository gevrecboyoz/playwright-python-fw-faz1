import requests
from requests import Response
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseAPIClient:
    """
    Thin wrapper around requests.Session.
    All API clients inherit from this — gives us central auth injection,
    logging, and response validation without repeating boilerplate.
    """

    def __init__(self, base_url: str, headers: dict | None = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(headers or {"Content-Type": "application/json"})

    def _url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"

    def get(self, path: str, params: dict | None = None, **kwargs) -> Response:
        url = self._url(path)
        logger.debug(f"GET {url} params={params}")
        response = self.session.get(url, params=params, **kwargs)
        self._log_response(response)
        return response

    def post(self, path: str, json: dict | None = None, **kwargs) -> Response:
        url = self._url(path)
        logger.debug(f"POST {url} body={json}")
        response = self.session.post(url, json=json, **kwargs)
        self._log_response(response)
        return response

    def put(self, path: str, json: dict | None = None, **kwargs) -> Response:
        url = self._url(path)
        logger.debug(f"PUT {url} body={json}")
        response = self.session.put(url, json=json, **kwargs)
        self._log_response(response)
        return response

    def patch(self, path: str, json: dict | None = None, **kwargs) -> Response:
        url = self._url(path)
        logger.debug(f"PATCH {url} body={json}")
        response = self.session.patch(url, json=json, **kwargs)
        self._log_response(response)
        return response

    def delete(self, path: str, **kwargs) -> Response:
        url = self._url(path)
        logger.debug(f"DELETE {url}")
        response = self.session.delete(url, **kwargs)
        self._log_response(response)
        return response

    def _log_response(self, response: Response):
        logger.debug(f"← {response.status_code} {response.url}")

    def set_auth_token(self, token: str):
        self.session.headers.update({"Authorization": f"Bearer {token}"})

    def close(self):
        self.session.close()
