import argparse
import ctypes
import sys

from password_auditor.auditor import run_audit

EXIT_OK = 0
EXIT_AUDIT_FAIL = 1   # granskningen klar, minst en kontroll FAIL
EXIT_CONFIG = 2       # felaktig eller saknad baseline
EXIT_ENV = 3          # fel miljö (inte Windows)
EXIT_PERMISSION = 4   # saknar administratörsbehörighet
EXIT_UNEXPECTED = 5   # oväntat fel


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

    args = parser.parse_args()

    try:
        check_environment()
        results = run_audit(args.baseline)   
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