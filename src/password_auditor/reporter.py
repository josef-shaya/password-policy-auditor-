"""
reporter.py - skriver ut rapporten i terminalen.

Filen gör bara en sak: visa resultatet. Den ändrar ingenting och
returnerar ingenting. Därför kan utskriften ändras (t.ex. till JSON)
utan att jämförelsen i validator.py påverkas.
"""


def print_report(results):
    """
    Skriver ut resultatet från lösenordspolicykontrollen.

    results är en lista. Varje post är en dictionary med nycklarna:
      "name"     - namnet på kontrollen
      "actual"   - värdet som datorn har
      "expected" - värdet som baseline kräver
      "status"   - "PASS" eller "FAIL"
    """

    # \n ger en tom rad före och efter rubriken.
    print("\n=== Password Policy Audit ===\n")

    passed = 0  # Räknare för godkända kontroller
    failed = 0  # Räknare för underkända kontroller

    for result in results:  # Går igenom en kontroll i taget
        status = result["status"]

        # f"..." är en f-sträng: {…} byts ut mot variabelns värde.
        # Exempel på utskrift: [FAIL] Minimum password length
        print(f"[{status}] {result['name']}")
        print(f"  Actual:   {result['actual']}")
        print(f"  Expected: {result['expected']}\n")  # \n ger en tom rad efter

        # Räkna för summan. Allt som inte är PASS räknas som FAIL här.
        if status == "PASS":
            passed += 1
        else:
            failed += 1

    # Summeringen längst ner
    print("-----------------------------")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("-----------------------------")