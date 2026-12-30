import pytest

from password_auditor.auditor import get_default_baseline_path, load_baseline
from password_auditor.reporter import print_report
from password_auditor.validator import validate_policy


def lockout_duration_check(actual, expected, threshold=5):
    """Evaluate one duration check using synthetic Windows policy values."""

    settings = {
        "MinimumPasswordLength": "12",
        "PasswordComplexity": "1",
        "PasswordHistorySize": "5",
        "MaximumPasswordAge": "90",
        "LockoutBadCount": str(threshold),
        "LockoutDuration": str(actual),
    }
    baseline = load_baseline(get_default_baseline_path())
    baseline["lockout_duration"] = expected
    results = validate_policy(settings, baseline)
    return next(
        result for result in results if result["name"] == "Lockout duration"
    )


@pytest.mark.parametrize(
    ("actual", "expected", "status"),
    [
        (0, 15, "FAIL"),
        (14, 15, "FAIL"),
        (15, 15, "PASS"),
        (0, 0, "PASS"),
        (15, 0, "FAIL"),
    ],
)
def test_duration_matches_unlock_mode_and_minimum(actual, expected, status):
    result = lockout_duration_check(actual, expected)

    assert result["actual"] == actual
    assert result["expected"] == expected
    assert result["status"] == status


@pytest.mark.parametrize("quiet", [False, True])
def test_report_explains_manual_unlock(quiet, capsys):
    print_report([lockout_duration_check(0, 15)], quiet=quiet)
    output = capsys.readouterr().out

    assert "[FAIL] Lockout duration" in output
    assert "Actual:   0 (administrator must unlock the account manually)" in output
    assert "Expected: 15" in output


def test_report_explains_manual_unlock_requirement(capsys):
    print_report([lockout_duration_check(15, 0)])
    output = capsys.readouterr().out

    assert "[FAIL] Lockout duration" in output
    assert "Expected: 0 (administrator must unlock the account manually)" in output


@pytest.mark.parametrize(("actual", "expected"), [(0, 0), (15, 15)])
def test_disabled_lockout_cannot_meet_duration_requirement(actual, expected):
    result = lockout_duration_check(actual, expected, threshold=0)

    assert result["status"] == "FAIL"
    assert result["actual_display"] == "Account lockout disabled (threshold 0)"
