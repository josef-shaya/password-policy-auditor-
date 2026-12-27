"""
test_auditor.py - automatiska tester för validator.py.

pytest letar själv upp funktioner vars namn börjar på "test_" och kör dem.
Ett test är godkänt om alla "assert"-rader stämmer, annars underkänt.

Testerna anropar bara validate_policy med påhittade värden. De läser inte
från Windows och kräver ingen administratör, så de går att köra var som helst.
Kör dem med:  pytest -v
"""

# Hämtar funktionen som ska testas. Det fungerar tack vare pytest.ini,
# som talar om att källkoden ligger i mappen "src".
from password_auditor.validator import validate_policy


def test_password_policy_passes():
    """Testar att en policy som uppfyller alla krav ger sex PASS."""

    # Påhittad Windows-policy. Värdena är text, precis som secedit ger dem.
    # Varje värde ligger EXAKT på gränsen till vad baseline kräver,
    # så testet kontrollerar också att >= och <= i validatorn är rätt.
    settings = {
        "MinimumPasswordLength": "12",
        "PasswordComplexity": "1",
        "PasswordHistorySize": "5",
        "MaximumPasswordAge": "90",
        "LockoutBadCount": "5",
        "LockoutDuration": "15"
    }

    # Kraven. Samma värden som i config/baseline.json.
    baseline = {
        "minimum_password_length": 12,
        "password_complexity": True,
        "password_history": 5,
        "maximum_password_age": 90,
        "lockout_threshold": 5,
        "lockout_duration": 15
    }

    results = validate_policy(settings, baseline)  # Kör jämförelsen

    assert len(results) == 6  # Det ska finnas ett resultat per kontroll, sex totalt

    # Går igenom alla resultat och kräver att varje status är "PASS".
    assert all(result["status"] == "PASS" for result in results)


def test_password_policy_fails():
    """Testar att en svag policy ger fem FAIL och ett PASS."""

    # Samma värden som din riktiga dator hade vid första körningen.
    settings = {
        "MinimumPasswordLength": "0",   # kräver 12, ska ge FAIL
        "PasswordComplexity": "0",      # kräver på, ska ge FAIL
        "PasswordHistorySize": "0",     # kräver 5, ska ge FAIL
        "MaximumPasswordAge": "42",     # högst 90, ska ge PASS
        "LockoutBadCount": "10",        # högst 5, ska ge FAIL
        "LockoutDuration": "10"         # minst 15, ska ge FAIL
    }

    baseline = {
        "minimum_password_length": 12,
        "password_complexity": True,
        "password_history": 5,
        "maximum_password_age": 90,
        "lockout_threshold": 5,
        "lockout_duration": 15
    }

    results = validate_policy(settings, baseline)

    assert len(results) == 6  # Fortfarande sex kontroller

    # r["status"] == "FAIL" är True (räknas som 1) eller False (räknas som 0).
    # sum(...) adderar alltså antalet FAIL, som ska vara exakt 5.
    assert sum(r["status"] == "FAIL" for r in results) == 5