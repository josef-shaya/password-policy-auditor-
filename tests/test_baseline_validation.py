import json

import pytest

from password_auditor import main as auditor_main
from password_auditor.auditor import load_baseline
from password_auditor.validator import validate_baseline


VALID_BASELINE = {
    "minimum_password_length": 12,
    "password_complexity": True,
    "password_history": 5,
    "maximum_password_age": 90,
    "lockout_threshold": 5,
    "lockout_duration": 15,
}


def test_loads_valid_baseline(tmp_path):
    baseline_path = tmp_path / "baseline.json"
    baseline_path.write_text(json.dumps(VALID_BASELINE), encoding="utf-8")

    assert load_baseline(baseline_path) == VALID_BASELINE


def test_accepts_zero_lockout_duration(tmp_path):
    baseline_path = tmp_path / "baseline.json"
    baseline = {**VALID_BASELINE, "lockout_duration": 0}
    baseline_path.write_text(json.dumps(baseline), encoding="utf-8")

    assert load_baseline(baseline_path)["lockout_duration"] == 0


def test_default_baseline_contains_all_valid_settings():
    baseline = load_baseline("config/baseline.json")

    assert baseline["lockout_duration"] == 15


@pytest.mark.parametrize(
    ("baseline", "error"),
    [
        ({key: value for key, value in VALID_BASELINE.items()
          if key != "lockout_duration"}, "saknar obligatoriska"),
        ({**VALID_BASELINE, "extra_setting": 1}, "okända inställningar"),
        ({**VALID_BASELINE, "minimum_password_length": True}, "heltal"),
        ({**VALID_BASELINE, "password_complexity": 1}, "true eller false"),
        ({**VALID_BASELINE, "minimum_password_length": -1}, "mellan 1 och 128"),
        ({**VALID_BASELINE, "password_history": 25}, "mellan 0 och 24"),
        ({**VALID_BASELINE, "maximum_password_age": 0}, "mellan 1 och 999"),
        ({**VALID_BASELINE, "lockout_threshold": 1000}, "mellan 1 och 999"),
        ({**VALID_BASELINE, "lockout_duration": 100000}, "mellan 0 och 99999"),
    ],
)
def test_rejects_invalid_baseline_values(baseline, error):
    with pytest.raises(ValueError, match=error):
        validate_baseline(baseline)


@pytest.mark.parametrize("baseline", [[], None, "not an object"])
def test_rejects_non_object_baseline(baseline):
    with pytest.raises(ValueError, match="JSON-objekt"):
        validate_baseline(baseline)


def test_rejects_invalid_json_with_clear_error(tmp_path):
    baseline_path = tmp_path / "baseline.json"
    baseline_path.write_text("{invalid", encoding="utf-8")

    with pytest.raises(ValueError, match="ogiltig JSON"):
        load_baseline(baseline_path)


def test_invalid_baseline_exits_without_traceback(tmp_path, monkeypatch, capsys):
    baseline_path = tmp_path / "baseline.json"
    baseline_path.write_text(
        json.dumps({**VALID_BASELINE, "password_history": -1}),
        encoding="utf-8",
    )
    monkeypatch.setattr(auditor_main, "check_environment", lambda: None)
    monkeypatch.setattr(
        "sys.argv",
        ["password-auditor", "--baseline", str(baseline_path)],
    )

    exit_code = auditor_main.main()
    captured = capsys.readouterr()

    assert exit_code == auditor_main.EXIT_CONFIG
    assert "password_history" in captured.err
    assert "Traceback" not in captured.err



@pytest.mark.parametrize("value", ["true", "false"])
def test_rejects_string_boolean_values(value):
    baseline = {**VALID_BASELINE, "password_complexity": value}

    with pytest.raises(ValueError, match="true eller false"):
        validate_baseline(baseline)


@pytest.mark.parametrize("value", [True, False])
def test_accepts_boolean_values(value):
    baseline = {**VALID_BASELINE, "password_complexity": value}

    validate_baseline(baseline)
