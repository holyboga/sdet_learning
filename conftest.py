import json
from pathlib import Path

import pytest


def load_quarantine_items():
    quarantine_path = Path(__file__).with_name("quarantine.json")
    if not quarantine_path.exists():
        return []
    with quarantine_path.open(encoding="utf-8") as quarantine_file:
        return json.load(quarantine_file)


def pytest_collection_modifyitems(items):
    quarantine_items = load_quarantine_items()
    for test_item in items:
        for quarantine_item in quarantine_items:
            match = quarantine_item["match"]
            if match in test_item.nodeid:
                reason = quarantine_item.get("reason", "Quarantined flaky test")
                ticket = quarantine_item.get("ticket", "no-ticket")
                test_item.add_marker(pytest.mark.skip(reason=f"{reason} ({ticket})"))
