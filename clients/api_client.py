import json
import urllib.error
import urllib.parse
import urllib.request


class ApiClient:
    def __init__(self, base_url, token="", timeout=20):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def get(self, endpoint, query=None):
        return self.request("GET", endpoint, query=query)

    def post(self, endpoint, payload=None):
        return self.request("POST", endpoint, payload=payload)

    def patch(self, endpoint, payload=None):
        return self.request("PATCH", endpoint, payload=payload)

    def delete(self, endpoint):
        return self.request("DELETE", endpoint)

    def request(self, method, endpoint, payload=None, query=None):
        url = self.build_url(endpoint, query)
        body = None
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return {
                    "status": response.getcode(),
                    "body": parse_json_or_text(response.read().decode("utf-8")),
                    "headers": dict(response.headers),
                }
        except urllib.error.HTTPError as error:
            raw_body = error.read().decode("utf-8") if error.fp else ""
            return {
                "status": error.code,
                "body": parse_json_or_text(raw_body),
                "headers": dict(error.headers),
            }

    def build_url(self, endpoint, query=None):
        normalized_endpoint = endpoint if endpoint.startswith("/") else f"/{endpoint}"
        url = f"{self.base_url}{normalized_endpoint}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        return url


def parse_json_or_text(raw_body):
    if not raw_body:
        return None
    try:
        return json.loads(raw_body)
    except json.JSONDecodeError:
        return raw_body
