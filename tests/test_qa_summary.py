import importlib.util
from pathlib import Path


def load_module():
    module_path = Path(__file__).resolve().parents[1] / "scripts" / "qa_summary.py"
    spec = importlib.util.spec_from_file_location("qa_summary", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_calculate_pass_rate_returns_zero_for_empty_run():
    qa_summary = load_module()
    assert qa_summary.calculate_pass_rate(0, 0, 0) == 0


def test_build_summary_calculates_total_and_pass_rate():
    qa_summary = load_module()
    summary = qa_summary.build_summary(passed=8, failed=1, blocked=1)
    assert summary["total"] == 10
    assert summary["pass_rate"] == 80.0
