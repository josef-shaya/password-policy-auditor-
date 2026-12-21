
import subprocess
import tempfile
from pathlib import Path


def read_windows_policy():
    """
    Exporterar Windows lokala säkerhetspolicy
    och läser inställningarna från exportfilen.
    """

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            policy_file = Path(temp_dir) / "policy.inf"

            result = subprocess.run(
                [
                    "secedit",
                    "/export",
                    "/cfg",
                    str(policy_file),
                    "/quiet"
                ],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                raise RuntimeError(
                    "Kunde inte exportera Windows säkerhetspolicy."
                )

            if not policy_file.exists():
                raise FileNotFoundError(
                    "Windows skapade ingen policyfil."
                )

            settings = {}

            for line in policy_file.read_text(
                encoding="utf-16"
            ).splitlines():

                line = line.strip()

                if "=" in line:
                    key, value = line.split("=", 1)
                    settings[key.strip()] = value.strip()

            return settings

    except subprocess.TimeoutExpired:
        raise RuntimeError(
            "Exporten av säkerhetspolicyn tog för lång tid."
        )

    except OSError as error:
        raise RuntimeError(
            f"Fel vid läsning av säkerhetspolicyn: {error}"
        ) from error
