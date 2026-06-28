import argparse
import json
import xml.etree.ElementTree as ElementTree
from pathlib import Path


def parse_junit(path):
    junit_path = Path(path)
    if not junit_path.exists():
        return {"exists": False, "tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    root = ElementTree.parse(junit_path).getroot()
    suites = root.findall("testsuite") if root.tag == "testsuites" else [root]
    totals = {"exists": True, "tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    for suite in suites:
        totals["tests"] += int(suite.attrib.get("tests", 0))
        totals["failures"] += int(suite.attrib.get("failures", 0))
        totals["errors"] += int(suite.attrib.get("errors", 0))
        totals["skipped"] += int(suite.attrib.get("skipped", 0))
    return totals


def parse_k6(path):
    k6_path = Path(path)
    if not k6_path.exists():
        return {"exists": False}
    with k6_path.open(encoding="utf-8") as k6_file:
        data = json.load(k6_file)
    metrics = data.get("metrics", {})
    duration = metrics.get("http_req_duration", {}).get("values", {})
    failed = metrics.get("http_req_failed", {}).get("values", {})
    return {
        "exists": True,
        "p95": duration.get("p(95)"),
        "avg": duration.get("avg"),
        "failed_rate": failed.get("rate"),
    }


def parse_quarantine(path):
    quarantine_path = Path(path)
    if not quarantine_path.exists():
        return []
    with quarantine_path.open(encoding="utf-8") as quarantine_file:
        return json.load(quarantine_file)


def aggregate(args):
    result = {
        "functional": parse_junit(args.junit),
        "performance": parse_k6(args.k6),
        "quarantine": parse_quarantine(args.quarantine),
    }
    with Path(args.output).open("w", encoding="utf-8") as output_file:
        json.dump(result, output_file, ensure_ascii=False, indent=2)
    return result


def parse_args():
    parser = argparse.ArgumentParser(description="Aggregate SDET test reports.")
    parser.add_argument("--junit", default="reports/junit-functional.xml")
    parser.add_argument("--k6", default="reports/k6-summary.json")
    parser.add_argument("--quarantine", default="quarantine.json")
    parser.add_argument("--output", default="reports/aggregated_results.json")
    return parser.parse_args()


def main():
    args = parse_args()
    result = aggregate(args)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
