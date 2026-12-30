"""
validator.py - jämför datorns policy med baseline och avgör PASS eller FAIL.

Det här är programmets "hjärna". Filen gör ingen utskrift och läser inga
filer. Den får in två dictionaries och ger tillbaka en lista med resultat:

  settings - datorns verkliga policy (från policy_reader.py). Alla värden är text.
  baseline - kraven (från baseline.json). Värdena är redan tal eller true/false.

Eftersom filen inte rör Windows eller terminalen är den enkel att testa med
pytest, med påhittade värden.
"""

BASELINE_RANGES = {
    "minimum_password_length": (1, 128),
    "password_history": (0, 24),
    "maximum_password_age": (1, 999),
    "lockout_threshold": (1, 999),
    "lockout_duration": (0, 99999),
}

BASELINE_BOOLEAN_SETTINGS = {"password_complexity"}


def validate_baseline(baseline):
    """Validate the structure, types, and supported ranges of a baseline."""

    if not isinstance(baseline, dict):
        raise ValueError("Baseline-filen måste innehålla ett JSON-objekt.")

    required_settings = set(BASELINE_RANGES) | BASELINE_BOOLEAN_SETTINGS
    missing_settings = sorted(required_settings - baseline.keys())
    if missing_settings:
        raise ValueError(
            "Baseline saknar obligatoriska inställningar: "
            + ", ".join(missing_settings)
        )

    unknown_settings = sorted(baseline.keys() - required_settings)
    if unknown_settings:
        raise ValueError(
            "Baseline innehåller okända inställningar: "
            + ", ".join(unknown_settings)
        )

    for name in sorted(BASELINE_BOOLEAN_SETTINGS):
        if type(baseline[name]) is not bool:
            raise ValueError(
                f"Baseline-inställningen '{name}' måste vara true eller false."
            )

    for name, (minimum, maximum) in BASELINE_RANGES.items():
        value = baseline[name]
        if type(value) is not int:
            raise ValueError(
                f"Baseline-inställningen '{name}' måste vara ett heltal."
            )
        if not minimum <= value <= maximum:
            raise ValueError(
                f"Baseline-inställningen '{name}' måste vara mellan "
                f"{minimum} och {maximum}."
            )


def validate_policy(settings, baseline):
    """
    Jämför Windows lösenordspolicy med säkerhetsbaselinen.
    Returnerar en lista med kontrollresultat.
    """

    validate_baseline(baseline)
    results = []  # Här samlas ett resultat per kontroll (sex stycken)

    def add_result(
        name, actual, expected, passed, *,
        actual_display=None, expected_display=None,
    ):
        """Hjälpfunktion som lägger till ett resultat i listan.

        Den ligger inuti validate_policy, så den kan använda "results" direkt.
        Det sparar att skriva samma sex rader sex gånger.
        """
        result = {
            "name": name,          # Kontrollens namn, visas i rapporten
            "actual": actual,      # Värdet datorn har
            "expected": expected,  # Värdet baseline kräver
            # Ett uttryck på en rad: "PASS" om passed är True, annars "FAIL".
            "status": "PASS" if passed else "FAIL"
        }
        if actual_display is not None:
            result["actual_display"] = actual_display
        if expected_display is not None:
            result["expected_display"] = expected_display
        results.append(result)

    # Alla jämförelser ligger i ett try-block, så att fel (t.ex. en saknad
    # inställning) fångas längst ner och blir ett tydligt felmeddelande.
    try:
        # ------------------------------------------------------------
        # 1. Minsta lösenordslängd
        # ------------------------------------------------------------
        # settings[...] är text (t.ex. "12"). int() gör om den till ett tal,
        # annars går det inte att jämföra storlek.
        actual = int(settings["MinimumPasswordLength"])
        expected = baseline["minimum_password_length"]
        add_result(
            "Minimum password length",
            actual,
            expected,
            actual >= expected   # Datorn ska kräva minst lika många tecken som baseline
        )

        # ------------------------------------------------------------
        # 2. Lösenordskomplexitet
        # ------------------------------------------------------------
        # Windows lagrar det som 1 (på) eller 0 (av). Baseline har true/false.
        actual = int(settings["PasswordComplexity"])
        expected = baseline["password_complexity"]
        add_result(
            "Password complexity",
            actual,
            expected,
            # Om baseline kräver true ska Windows ha 1, annars 0.
            actual == (1 if expected else 0)
        )

        # ------------------------------------------------------------
        # 3. Lösenordshistorik (hur många gamla lösenord som sparas)
        # ------------------------------------------------------------
        actual = int(settings["PasswordHistorySize"])
        expected = baseline["password_history"]
        add_result(
            "Password history",
            actual,
            expected,
            actual >= expected   # Fler sparade lösenord är striktare, så minst baseline
        )

        # ------------------------------------------------------------
        # 4. Maximal lösenordsålder (dagar innan lösenordet måste bytas)
        # ------------------------------------------------------------
        actual = int(settings["MaximumPasswordAge"])
        expected = baseline["maximum_password_age"]
        add_result(
            "Maximum password age",
            actual,
            expected,
            # Här är LÄGRE striktare, så högst baseline. Kravet actual > 0
            # behövs eftersom Windows använder 0 eller -1 för "löper aldrig ut",
            # vilket inte ska räknas som godkänt.
            actual > 0 and actual <= expected
        )

        # ------------------------------------------------------------
        # 5. Kontolåsning: antal felaktiga försök innan kontot låses
        # ------------------------------------------------------------
        lockout_threshold = int(settings["LockoutBadCount"])
        lockout_enabled = lockout_threshold > 0
        expected = baseline["lockout_threshold"]
        add_result(
            "Lockout threshold",
            lockout_threshold,
            expected,
            # Färre tillåtna försök är striktare, så högst baseline.
            # 0 betyder "ingen låsning alls" och ska inte räknas som godkänt.
            lockout_enabled and lockout_threshold <= expected
        )

        # ------------------------------------------------------------
        # 6. Kontolåsningens varaktighet (minuter)
        # ------------------------------------------------------------
        actual = int(settings["LockoutDuration"])
        expected = baseline["lockout_duration"]
        manual_unlock = "0 (administrator must unlock the account manually)"

        actual_display = None
        if lockout_threshold == 0:
            actual_display = "Account lockout disabled (threshold 0)"
        elif lockout_enabled and actual == 0:
            actual_display = manual_unlock

        # A zero baseline requires manual unlock. Positive values set a minimum
        # for the configured automatic lockout duration.
        if expected == 0:
            passed = lockout_enabled and actual == 0
        else:
            passed = lockout_enabled and actual >= expected

        add_result(
            "Lockout duration",
            actual,
            expected,
            passed,
            actual_display=actual_display,
            expected_display=manual_unlock if expected == 0 else None,
        )

    except KeyError as error:
        # En nyckel saknades, antingen i Windows policy eller i baseline.
        # {error} visar nyckelns namn. Meddelandet nämner bara Windows policy,
        # så det kan vara missvisande om det är baseline som saknar nyckeln.
        raise ValueError(
            f"Windows policy saknar inställningen: {error}"
        ) from error

    except (ValueError, TypeError) as error:
        # ValueError: int() fick text som inte är ett tal (t.ex. "abc").
        # TypeError: en jämförelse mellan typer som inte går ihop.
        raise ValueError(
            f"Ogiltigt värde i säkerhetspolicyn: {error}"
        ) from error

    # Alla fel ovan blir ett ValueError, som main.py fångar och ger exit 2.
    return results  # Listan går vidare till reporter.py och count_failures()
