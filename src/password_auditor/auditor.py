
"""
auditor.py - dirigenten som styr hela granskningen.

Vad filen gör, i ordning:
  1. Hittar och läser baseline-filen.
  2. Hämtar datorns verkliga policy.
  3. Jämför de två.
  4. Skriver ut rapporten.
"""

import json
from pathlib import Path

from password_auditor.policy_reader import read_windows_policy
from password_auditor.validator import validate_policy
from password_auditor.reporter import print_report


def get_default_baseline_path():
    """Ger sökvägen till standardfilen config/baseline.json."""

    project_root = Path(__file__).resolve().parents[2]
    return project_root / "config" / "baseline.json"


def load_baseline(path):
    """Läser baseline-filen och ger tillbaka innehållet som en dictionary."""

    path = Path(path)

    try:
        with path.open("r", encoding="utf-8") as file:
            baseline = json.load(file)

    except FileNotFoundError:
        raise ValueError(f"Baseline-filen hittades inte: {path}")

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Baseline-filen innehåller ogiltig JSON: {error}"
        ) from error

    except OSError as error:
        raise ValueError(
            f"Kunde inte läsa baseline-filen {path}: {error}"
        ) from error

    if not isinstance(baseline, dict):
        raise ValueError("Baseline-filen måste innehålla ett JSON-objekt.")

    return baseline


def run_audit(baseline_path=None, quiet=False):
    """
    Kör hela granskningen av Windows lösenordspolicy.

    quiet=True visar endast kontroller som fått FAIL.

    Returnerar listan med resultat så att main.py kan räkna FAIL.
    """

    if baseline_path is None:
        baseline_path = get_default_baseline_path()

    baseline = load_baseline(baseline_path)
    settings = read_windows_policy()
    results = validate_policy(settings, baseline)

    print_report(results, quiet=quiet)

    return results
