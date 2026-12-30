
"""
main.py - programmets startpunkt.

Vad filen gör, i ordning:
  1. Läser flaggor från kommandoraden (--help, --version, --baseline, --quiet).
  2. Kontrollerar att programmet körs på Windows som administratör.
  3. Kör granskningen av lösenordspolicyn (via auditor.py).
  4. Gör om resultatet till en exit-kod som andra program kan läsa.
"""

import argparse
import ctypes
import sys

from password_auditor.auditor import run_audit

EXIT_OK = 0
EXIT_AUDIT_FAIL = 1
EXIT_CONFIG = 2
EXIT_ENV = 3
EXIT_PERMISSION = 4
EXIT_UNEXPECTED = 5


def check_environment():
    """Kontrollerar att programmet körs i rätt miljö."""

    if sys.platform != "win32":
        raise RuntimeError("Programmet måste köras på Windows.")

    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except Exception as error:
        raise RuntimeError(
            "Kunde inte kontrollera administratörsbehörighet."
        ) from error

    if not is_admin:
        raise PermissionError(
            "Starta PowerShell eller VS Code som administratör."
        )


def count_failures(results):
    """Räknar hur många kontroller som fick FAIL."""

    if isinstance(results, dict):
        results = results.values()

    failed = 0

    for result in results:
        if isinstance(result, dict):
            status = result.get("status")
            passed = result.get("passed")
        else:
            status = getattr(result, "status", None)
            passed = getattr(result, "passed", None)

        if status is not None:
            if str(status).upper() == "FAIL":
                failed += 1
        elif passed is False:
            failed += 1

    return failed


def main():
    """Startar programmet och returnerar en exit-kod."""

    parser = argparse.ArgumentParser(
        description="Granskar Windows lokala lösenordspolicy."
    )

    parser.add_argument(
        "--version",
        action="version",
        version="Password Policy Auditor 1.0.0"
    )

    parser.add_argument(
        "--baseline",
        metavar="FIL",
        help="Sökväg till baseline-fil (standard: config/baseline.json)"
    )

    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Visa endast kontroller som fått FAIL."
    )

    args = parser.parse_args()

    try:
        check_environment()

        # Kör granskningen.
        # quiet skickas vidare så att rapportören kan filtrera resultatet.
        results = run_audit(
            args.baseline,
            quiet=args.quiet
        )

        if count_failures(results):
            return EXIT_AUDIT_FAIL

        return EXIT_OK

    except PermissionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_PERMISSION

    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_ENV

    except (ValueError, FileNotFoundError, KeyError) as error:
        print(f"ERROR: Felaktig konfiguration: {error}", file=sys.stderr)
        return EXIT_CONFIG

    except Exception as error:
        print(
            f"ERROR: Oväntat fel ({type(error).__name__}): {error}",
            file=sys.stderr,
        )
        return EXIT_UNEXPECTED


if __name__ == "__main__":
    sys.exit(main())
