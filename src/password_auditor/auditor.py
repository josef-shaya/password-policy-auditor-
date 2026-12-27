"""
auditor.py - dirigenten som styr hela granskningen.

Vad filen gör, i ordning:
  1. Hittar och läser baseline-filen (facit med de värden policyn bör ha).
  2. Hämtar datorns verkliga policy (via policy_reader.py).
  3. Jämför de två (via validator.py).
  4. Skriver ut rapporten (via reporter.py).
"""

import json                # För att läsa baseline-filen, som är i JSON-format
from pathlib import Path   # Hanterar filsökvägar på ett säkert sätt (fungerar på alla OS)

# Hämtar de tre hjälpfunktionerna från de andra filerna i paketet.
from password_auditor.policy_reader import read_windows_policy  # Läser Windows policy
from password_auditor.validator import validate_policy          # Jämför policy mot baseline
from password_auditor.reporter import print_report              # Skriver ut rapporten


def get_default_baseline_path():
    """Ger sökvägen till standardfilen config/baseline.json."""

    # __file__ är sökvägen till den här filen (auditor.py).
    # .resolve() gör den till en fullständig sökväg.
    # .parents[2] går två mappar uppåt: password_auditor -> src -> projektets rot.
    # Därför fungerar det oavsett var man kör programmet ifrån.
    project_root = Path(__file__).resolve().parents[2]

    # Operatorn / sätter ihop sökvägsdelar: rot + config + baseline.json
    return project_root / "config" / "baseline.json"


def load_baseline(path):
    """Läser baseline-filen och ger tillbaka innehållet som en dictionary.

    Kastar ValueError med ett tydligt meddelande om något är fel.
    main.py fångar det och ger exit-kod 2.
    """

    path = Path(path)  # Gör om texten till ett Path-objekt (gör att man kan skicka in båda)

    try:
        # "with" öppnar filen och stänger den automatiskt, även om ett fel uppstår.
        # "r" betyder läsning. UTF-8 gör att å, ä och ö läses rätt.
        with path.open("r", encoding="utf-8") as file:
            baseline = json.load(file)  # Omvandlar JSON-texten till en Python-dictionary

    except FileNotFoundError:
        # Filen finns inte. Vi byter ut det tekniska felet mot ett tydligt.
        raise ValueError(f"Baseline-filen hittades inte: {path}")

    except json.JSONDecodeError as error:
        # Filen finns men innehåller ogiltig JSON (t.ex. saknade citattecken).
        raise ValueError(
            f"Baseline-filen innehåller ogiltig JSON: {error}"
        ) from error

    except OSError as error:
        # Övriga filfel, t.ex. saknad läsrättighet.
        raise ValueError(
            f"Kunde inte läsa baseline-filen {path}: {error}"
        ) from error

    # Giltig JSON kan vara en lista eller ett tal. Vi kräver ett objekt
    # (en dictionary med nycklar), annars fungerar inte jämförelsen.
    if not isinstance(baseline, dict):
        raise ValueError("Baseline-filen måste innehålla ett JSON-objekt.")

    return baseline


def run_audit(baseline_path=None):
    """
    Kör hela granskningen av Windows lösenordspolicy.
    Använder config/baseline.json om ingen annan fil anges.

    Returnerar listan med resultat, så att main.py kan räkna FAIL.
    """

    # None betyder att användaren inte angav --baseline. Då används standardfilen.
    if baseline_path is None:
        baseline_path = get_default_baseline_path()

    baseline = load_baseline(baseline_path)       # 1. Läs facit (baseline)
    settings = read_windows_policy()              # 2. Hämta datorns verkliga policy
    results = validate_policy(settings, baseline) # 3. Jämför, varje kontroll får PASS/FAIL

    print_report(results)                         # 4. Skriv ut rapporten

    return results  # main.py använder den här för att räkna FAIL och sätta exit-kod