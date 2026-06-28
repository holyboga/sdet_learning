import importlib.util
from pathlib import Path


def load_module():
    module_path = Path(__file__).resolve().parents[1] / "scripts" / "seed_test_users.py"
    spec = importlib.util.spec_from_file_location("seed_test_users", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generate_users_creates_predictable_count():
    seed_test_users = load_module()
    users = seed_test_users.generate_users(count=3, email_domain="example.test")
    assert len(users) == 3
    assert users[0]["email"].endswith("@example.test")
    assert users[0]["role"] == "member"


def test_normalize_user_rejects_invalid_email():
    seed_test_users = load_module()
    try:
        seed_test_users.normalize_user(
            {
                "email": "wrong-email",
                "first_name": "Seed",
                "last_name": "User",
                "role": "member",
            }
        )
    except ValueError as error:
        assert "Invalid email" in str(error)
    else:
        raise AssertionError("Expected ValueError")


def test_load_users_from_csv_reads_sample_data():
    seed_test_users = load_module()
    csv_path = Path(__file__).resolve().parents[1] / "data" / "users.sample.csv"
    users = seed_test_users.load_users_from_csv(csv_path)
    assert len(users) == 3
    assert users[0]["first_name"] == "Seed"
