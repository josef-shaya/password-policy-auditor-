
"""
reporter.py - skriver ut rapporten i terminalen.

Filen ansvarar endast för presentationen av resultatet.
"""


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
                print(f"[FAIL] {result['name']}")
                print(f"  Actual:   {result['actual']}")
                print(f"  Expected: {result['expected']}\n")

        return

    # Vanligt läge: visa hela rapporten.
    print("\n=== Password Policy Audit ===\n")

    for result in results:
        status = result["status"]

        print(f"[{status}] {result['name']}")
        print(f"  Actual:   {result['actual']}")
        print(f"  Expected: {result['expected']}\n")

    print("-----------------------------")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("-----------------------------")
