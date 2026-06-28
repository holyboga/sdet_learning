import argparse


def calculate_pass_rate(passed, failed, blocked):
    total = passed + failed + blocked
    if total == 0:
        return 0
    return round((passed / total) * 100, 2)


def build_summary(passed, failed, blocked):
    total = passed + failed + blocked
    pass_rate = calculate_pass_rate(passed, failed, blocked)
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "blocked": blocked,
        "pass_rate": pass_rate,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Build a short QA run summary.")
    parser.add_argument("--passed", type=int, required=True)
    parser.add_argument("--failed", type=int, required=True)
    parser.add_argument("--blocked", type=int, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    summary = build_summary(args.passed, args.failed, args.blocked)
    print(f"Total: {summary['total']}")
    print(f"Passed: {summary['passed']}")
    print(f"Failed: {summary['failed']}")
    print(f"Blocked: {summary['blocked']}")
    print(f"Pass rate: {summary['pass_rate']}%")


if __name__ == "__main__":
    main()
