
"""
reporter.py - skriver ut rapporten i terminalen.

Filen ansvarar endast för presentationen av resultatet.
"""


def _print_result(result):
    """Print one check, using descriptive values when the check supplies them."""

    print(f"[{result['status']}] {result['name']}")
    print(f"  Actual:   {result.get('actual_display', result['actual'])}")
    print(f"  Expected: {result.get('expected_display', result['expected'])}\n")


def print_report(results, quiet=False):
    """
    Skriver ut resultatet från lösenordspolicykontrollen.

    quiet=False:
        Visar alla kontroller och sammanfattning.

    quiet=True:
        Visar endast kontroller som fått FAIL.
        Om inga kontroller misslyckats visas ingenting.
    """

    passed = 0
    failed = 0

    # Räkna och samla resultaten.
    for result in results:
        status = result["status"]

        if status == "PASS":
            passed += 1
        else:
            failed += 1

    # Quiet-läge: visa endast FAIL.
    if quiet:
        for result in results:
            if result["status"] == "FAIL":
                _print_result(result)

        return

    # Vanligt läge: visa hela rapporten.
    print("\n=== Password Policy Audit ===\n")

    for result in results:
        _print_result(result)

    print("-----------------------------")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("-----------------------------")
