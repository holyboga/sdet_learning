import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


DEFAULT_ENDPOINT = "/users/"
DEFAULT_OUTPUT = "created-users-report.json"


def normalize_base_url(base_url):
    return base_url.rstrip("/")


def normalize_endpoint(endpoint):
    if endpoint.startswith("/"):
        return endpoint
    return f"/{endpoint}"


def is_valid_email(email):
    return "@" in email and "." in email.rsplit("@", 1)[-1]


def normalize_user(raw_user):
    email = str(raw_user.get("email", "")).strip()
    first_name = str(raw_user.get("first_name", "")).strip()
    last_name = str(raw_user.get("last_name", "")).strip()
    role = str(raw_user.get("role", "member")).strip() or "member"
    if not is_valid_email(email):
        raise ValueError(f"Invalid email: {email}")
    if not first_name:
        raise ValueError(f"Missing first_name for {email}")
    if not last_name:
        raise ValueError(f"Missing last_name for {email}")
    return {
        "email": email,
        "first_name": first_name,
        "last_name": last_name,
        "role": role,
    }


def load_users_from_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as users_file:
        reader = csv.DictReader(users_file)
        return [normalize_user(row) for row in reader]


def load_users_from_json(path):
    with Path(path).open(encoding="utf-8") as users_file:
        data = json.load(users_file)
    if not isinstance(data, list):
        raise ValueError("JSON input must be a list of user objects")
    return [normalize_user(row) for row in data]


def load_users(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".csv":
        return load_users_from_csv(path)
    if suffix == ".json":
        return load_users_from_json(path)
    raise ValueError("Input file must be .csv or .json")


def generate_users(count, email_domain):
    timestamp = int(time.time())
    users = []
    for index in range(1, count + 1):
        users.append(
            {
                "email": f"qa.seed.{timestamp}.{index:03d}@{email_domain}",
                "first_name": "Seed",
                "last_name": f"User{index:03d}",
                "role": "member",
            }
        )
    return users


def post_json(url, token, payload, timeout):
    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Authorization": f"Token {token}",
    }
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response_body = response.read().decode("utf-8")
            return response.getcode(), parse_json_or_text(response_body)
    except urllib.error.HTTPError as error:
        response_body = error.read().decode("utf-8") if error.fp else ""
        return error.code, parse_json_or_text(response_body)


def parse_json_or_text(raw_body):
    if not raw_body:
        return None
    try:
        return json.loads(raw_body)
    except json.JSONDecodeError:
        return raw_body


def build_report_item(user, dry_run, status=None, response=None):
    return {
        "email": user["email"],
        "dry_run": dry_run,
        "payload": user,
        "status": status,
        "response": response,
    }


def save_report(path, report):
    with Path(path).open("w", encoding="utf-8") as report_file:
        json.dump(report, report_file, ensure_ascii=False, indent=2)


def parse_args():
    parser = argparse.ArgumentParser(description="Generate and upload test users through API.")
    parser.add_argument("--input", help="CSV or JSON file with users.")
    parser.add_argument("--count", type=int, default=0, help="Generate N users instead of reading input file.")
    parser.add_argument("--email-domain", default="example.test")
    parser.add_argument("--base-url", default=os.environ.get("SDET_BASE_URL", ""))
    parser.add_argument("--endpoint", default=os.environ.get("SDET_CREATE_USER_ENDPOINT", DEFAULT_ENDPOINT))
    parser.add_argument("--token", default=os.environ.get("SDET_AUTH_TOKEN", ""))
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def collect_users(args):
    if args.input and args.count:
        raise ValueError("Use either --input or --count, not both")
    if args.input:
        return load_users(args.input)
    if args.count > 0:
        return generate_users(args.count, args.email_domain)
    raise ValueError("Provide --input or --count")


def seed_users(args):
    users = collect_users(args)
    endpoint = normalize_endpoint(args.endpoint)
    base_url = normalize_base_url(args.base_url)
    target_url = f"{base_url}{endpoint}" if base_url else endpoint
    report = {
        "target": target_url,
        "dry_run": args.dry_run,
        "users_total": len(users),
        "items": [],
    }
    if not args.dry_run and not base_url:
        raise ValueError("Real run requires --base-url or SDET_BASE_URL")
    if not args.dry_run and not args.token:
        raise ValueError("Real run requires --token or SDET_AUTH_TOKEN")
    for user in users:
        if args.dry_run:
            report["items"].append(build_report_item(user, dry_run=True))
            print(f"DRY-RUN create user: {user['email']}")
            continue
        status, response = post_json(target_url, args.token, user, args.timeout)
        report["items"].append(build_report_item(user, dry_run=False, status=status, response=response))
        print(f"POST {target_url} -> {status}: {user['email']}")
    save_report(args.output, report)
    return report


def main():
    try:
        args = parse_args()
        report = seed_users(args)
        print(f"Users processed: {report['users_total']}")
        print(f"Report saved: {args.output}")
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
