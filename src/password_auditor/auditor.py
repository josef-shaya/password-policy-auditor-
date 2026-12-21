import json
from pathlib import Path

from password_auditor.policy_reader import read_windows_policy
from password_auditor.validator import validate_policy
from password_auditor.reporter import print_report


def run_audit():
    """
    Kör hela granskningen av Windows lösenordspolicy.
    """

    project_root = Path(__file__).resolve().parents[2]
    baseline_path = project_root / "config" / "baseline.json"

    with baseline_path.open("r", encoding="utf-8") as file:
        baseline = json.load(file)

    settings = read_windows_policy()

    results = validate_policy(settings, baseline)

    print_report(results)

    return results