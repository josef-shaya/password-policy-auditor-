import argparse
import ctypes
import sys

from password_auditor.auditor import run_audit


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


def main():
    parser = argparse.ArgumentParser(
        description="Granskar Windows lokala lösenordspolicy."
    )

    parser.add_argument(
        "--version",
        action="version",
        version="Password Policy Auditor 1.0.0"
    )

    parser.parse_args()

    try:
        check_environment()
        run_audit()
        return 0

    except (RuntimeError, PermissionError, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())