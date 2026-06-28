import os

from clients.api_client import ApiClient


def test_frequent_manual_scenario_api_smoke():
    base_url = os.environ.get("SDET_BASE_URL")
    endpoint = os.environ.get("SDET_SCENARIO_ENDPOINT")
    token = os.environ.get("SDET_AUTH_TOKEN", "")
    if not base_url or not endpoint:
        print("SKIP: SDET_BASE_URL and SDET_SCENARIO_ENDPOINT are required")
        return
    client = ApiClient(base_url=base_url, token=token)
    response = client.get(endpoint)
    assert response["status"] == 200
    assert response["body"] is not None
