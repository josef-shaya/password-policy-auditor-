
def validate_policy(settings, baseline):
    """
    Jämför Windows lösenordspolicy med säkerhetsbaselinen.
    Returnerar en lista med kontrollresultat.
    """

    results = []

    def add_result(name, actual, expected, passed):
        results.append({
            "name": name,
            "actual": actual,
            "expected": expected,
            "status": "PASS" if passed else "FAIL"
        })

    try:
        # Minsta lösenordslängd
        actual = int(settings["MinimumPasswordLength"])
        expected = baseline["minimum_password_length"]
        add_result(
            "Minimum password length",
            actual,
            expected,
            actual >= expected
        )

        # Lösenordskomplexitet
        actual = int(settings["PasswordComplexity"])
        expected = baseline["password_complexity"]
        add_result(
            "Password complexity",
            actual,
            expected,
            actual == (1 if expected else 0)
        )

        # Lösenordshistorik
        actual = int(settings["PasswordHistorySize"])
        expected = baseline["password_history"]
        add_result(
            "Password history",
            actual,
            expected,
            actual >= expected
        )

        # Maximal lösenordsålder
        actual = int(settings["MaximumPasswordAge"])
        expected = baseline["maximum_password_age"]
        add_result(
            "Maximum password age",
            actual,
            expected,
            actual > 0 and actual <= expected
        )

        # Kontolåsning efter misslyckade försök
        actual = int(settings["LockoutBadCount"])
        expected = baseline["lockout_threshold"]
        add_result(
            "Lockout threshold",
            actual,
            expected,
            actual > 0 and actual <= expected
        )

        # Kontolåsningens varaktighet
        actual = int(settings["LockoutDuration"])
        expected = baseline["lockout_duration"]
        add_result(
            "Lockout duration",
            actual,
            expected,
            actual >= expected
        )

    except KeyError as error:
        raise ValueError(
            f"Windows policy saknar inställningen: {error}"
        ) from error

    except (ValueError, TypeError) as error:
        raise ValueError(
            f"Ogiltigt värde i säkerhetspolicyn: {error}"
        ) from error

    return results

