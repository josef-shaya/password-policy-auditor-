from password_auditor.validator import validate_policy


def test_password_policy_passes():
    settings = {
        "MinimumPasswordLength": "12",
        "PasswordComplexity": "1",
        "PasswordHistorySize": "5",
        "MaximumPasswordAge": "90",
        "LockoutBadCount": "5",
        "LockoutDuration": "15"
    }

    baseline = {
        "minimum_password_length": 12,
        "password_complexity": True,
        "password_history": 5,
        "maximum_password_age": 90,
        "lockout_threshold": 5,
        "lockout_duration": 15
    }

    results = validate_policy(settings, baseline)

    assert len(results) == 6
    assert all(result["status"] == "PASS" for result in results)


def test_password_policy_fails():
    settings = {
        "MinimumPasswordLength": "0",
        "PasswordComplexity": "0",
        "PasswordHistorySize": "0",
        "MaximumPasswordAge": "42",
        "LockoutBadCount": "10",
        "LockoutDuration": "10"
    }

    baseline = {
        "minimum_password_length": 12,
        "password_complexity": True,
        "password_history": 5,
        "maximum_password_age": 90,
        "lockout_threshold": 5,
        "lockout_duration": 15
    }

    results = validate_policy(settings, baseline)

    assert len(results) == 6
    assert sum(r["status"] == "FAIL" for r in results) == 5$env:PYTHONPATH = "$PWD\src"
python -m password_auditor.main