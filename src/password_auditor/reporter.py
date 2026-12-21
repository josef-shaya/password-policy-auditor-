def print_report(results):
    """
    Skriver ut resultatet från lösenordspolicykontrollen.
    """

    print("\n=== Password Policy Audit ===\n")

    passed = 0
    failed = 0

    for result in results:
        status = result["status"]

        print(f"[{status}] {result['name']}")
        print(f"  Actual:   {result['actual']}")
        print(f"  Expected: {result['expected']}\n")

        if status == "PASS":
            passed += 1
        else:
            failed += 1

    print("-----------------------------")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("-----------------------------")