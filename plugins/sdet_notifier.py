import json
import os
import urllib.request


def pytest_addoption(parser):
    parser.addoption("--sdet-notify", action="store_true", help="Send SDET run summary notification.")


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if not config.getoption("--sdet-notify"):
        return
    summary = build_summary(terminalreporter, exitstatus)
    send_notifications(summary)


def build_summary(terminalreporter, exitstatus):
    stats = terminalreporter.stats
    passed = len(stats.get("passed", []))
    failed = len(stats.get("failed", []))
    skipped = len(stats.get("skipped", []))
    errors = len(stats.get("error", []))
    return {
        "status": "failed" if exitstatus else "passed",
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "errors": errors,
        "ci_job_url": os.environ.get("CI_JOB_URL", ""),
        "report_url": os.environ.get("SDET_REPORT_URL", ""),
    }


def send_notifications(summary):
    message = format_message(summary)
    slack_webhook = os.environ.get("SDET_SLACK_WEBHOOK_URL")
    telegram_token = os.environ.get("SDET_TELEGRAM_BOT_TOKEN")
    telegram_chat_id = os.environ.get("SDET_TELEGRAM_CHAT_ID")
    if slack_webhook:
        post_json(slack_webhook, {"text": message})
    if telegram_token and telegram_chat_id:
        telegram_url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
        post_json(telegram_url, {"chat_id": telegram_chat_id, "text": message})


def format_message(summary):
    lines = [
        f"SDET tests: {summary['status']}",
        f"passed={summary['passed']} failed={summary['failed']} skipped={summary['skipped']} errors={summary['errors']}",
    ]
    if summary["ci_job_url"]:
        lines.append(f"CI: {summary['ci_job_url']}")
    if summary["report_url"]:
        lines.append(f"Report: {summary['report_url']}")
    return "\n".join(lines)


def post_json(url, payload):
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.getcode()
