"""
main.py - programmets startpunkt.

Vad filen gör, i ordning:
  1. Läser flaggor från kommandoraden (--help, --version, --baseline).
  2. Kontrollerar att programmet körs på Windows som administratör.
  3. Kör granskningen av lösenordspolicyn (via auditor.py).
  4. Gör om resultatet till en exit-kod som andra program kan läsa.
"""

import argparse   # Pythons inbyggda bibliotek för flaggor som --help
import ctypes     # Låter Python anropa funktioner i Windows (används för admin-kollen)
import sys        # Systeminfo: operativsystem, felkanal (stderr) och sys.exit

# Importerar funktionen som kör hela granskningen från filen auditor.py.
# Fungerar bara om Python hittar paketet, därför sätter vi PYTHONPATH till "src".
from password_auditor.auditor import run_audit

# ---------------------------------------------------------------------------
# Exit-koder. Namngivna konstanter gör koden lättare att läsa än "return 4".
# Andra program (t.ex. skript) kan läsa koden och reagera på resultatet.
# ---------------------------------------------------------------------------
EXIT_OK = 0           # Granskningen klar, alla kontroller PASS
EXIT_AUDIT_FAIL = 1   # Granskningen klar, minst en kontroll FAIL
EXIT_CONFIG = 2       # Felaktig eller saknad baseline-fil
EXIT_ENV = 3          # Fel miljö (inte Windows, eller secedit fungerar inte)
EXIT_PERMISSION = 4   # Saknar administratörsbehörighet
EXIT_UNEXPECTED = 5   # Något oväntat gick fel


def check_environment():
    """Kontrollerar att programmet körs i rätt miljö.

    Kastar ett fel om något är fel. Funktionen returnerar ingenting
    när allt är OK.
    """

    # sys.platform är "win32" på all Windows (även 64-bit).
    if sys.platform != "win32":
        # raise avbryter funktionen och skickar felet uppåt till main().
        raise RuntimeError("Programmet måste köras på Windows.")

    try:
        # Frågar Windows om den som kör programmet är administratör.
        # Ger ett tal som inte är noll om svaret är ja.
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except Exception as error:
        # Om själva anropet misslyckas ger vi ett tydligt felmeddelande.
        # "from error" sparar det ursprungliga felet som orsak (hjälper vid felsökning).
        raise RuntimeError(
            "Kunde inte kontrollera administratörsbehörighet."
        ) from error

    if not is_admin:
        # secedit (som läser policyn) kräver administratör, så vi stoppar här
        # med ett meddelande som säger vad användaren ska göra.
        raise PermissionError(
            "Starta PowerShell eller VS Code som administratör."
        )


def count_failures(results):
    """Räknar hur många kontroller som fick FAIL.

    results är listan med resultat från granskningen. Varje resultat
    är en dictionary med bland annat nyckeln "status" ("PASS" eller "FAIL").
    """

    # Om resultaten är en dictionary tar vi bara dess värden,
    # så att loopen nedan fungerar oavsett format.
    if isinstance(results, dict):
        results = results.values()

    failed = 0  # Räknare för antal FAIL

    for result in results:  # Går igenom en kontroll i taget
        if isinstance(result, dict):
            status = result.get("status")   # .get ger None om nyckeln saknas (inget fel)
            passed = result.get("passed")
        else:
            # Om resultatet är ett objekt i stället för en dictionary.
            status = getattr(result, "status", None)
            passed = getattr(result, "passed", None)

        if status is not None:
            # str(...).upper() gör att "fail" och "Fail" också räknas.
            if str(status).upper() == "FAIL":
                failed += 1  # Öka räknaren med ett
        elif passed is False:
            # Reservväg: om det inte finns någon status men passed är False.
            failed += 1

    return failed  # Ger tillbaka antalet misslyckade kontroller


def main():
    """Startar programmet och returnerar en exit-kod."""

    # Skapar flaggtolkaren. description visas när man kör --help.
    parser = argparse.ArgumentParser(
        description="Granskar Windows lokala lösenordspolicy."
    )

    # --version skriver ut versionen och avslutar programmet direkt.
    parser.add_argument(
        "--version",
        action="version",
        version="Password Policy Auditor 1.0.0"
    )

    # --baseline FIL låter användaren välja en annan baseline-fil.
    # Utan flaggan blir args.baseline None och standardfilen används.
    parser.add_argument(
        "--baseline",
        metavar="FIL",  # Namnet som visas i --help
        help="Sökväg till baseline-fil (standard: config/baseline.json)"
    )

    # Läser vad användaren skrev på kommandoraden och sparar det i args.
    # --help och --version hanteras av argparse, som själv avslutar programmet.
    args = parser.parse_args()

    # try: försök köra koden. Om ett fel kastas hoppar programmet
    # till rätt "except" nedan i stället för att krascha.
    try:
        check_environment()                  # 1. Rätt miljö och administratör?
        results = run_audit(args.baseline)   # 2. Kör granskningen och skriv ut rapporten
        if count_failures(results):          # 3. Fanns det minst ett FAIL?
            return EXIT_AUDIT_FAIL           #    Ja: exit 1
        return EXIT_OK                       #    Nej: exit 0

    # Varje feltyp får sin egen exit-kod. Python provar blocken uppifrån och
    # ner och använder det första som passar. "except Exception" fångar allt
    # annat, så det måste stå sist.
    except PermissionError as error:
        # Saknar administratör. Felet skrivs till stderr (felkanalen),
        # så att det skiljs från den vanliga rapporten.
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_PERMISSION

    except RuntimeError as error:
        # Fel miljö, eller secedit misslyckades.
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_ENV

    except (ValueError, FileNotFoundError, KeyError) as error:
        # Problem med baseline: saknas, trasig JSON eller fel format.
        print(f"ERROR: Felaktig konfiguration: {error}", file=sys.stderr)
        return EXIT_CONFIG

    except Exception as error:
        # Sista skyddsnätet: ett oväntat fel ger ett kontrollerat
        # meddelande och exit 5 i stället för en stacktrace.
        # type(error).__name__ är felets typnamn, t.ex. "TypeError".
        print(
            f"ERROR: Oväntat fel ({type(error).__name__}): {error}",
            file=sys.stderr,
        )
        return EXIT_UNEXPECTED


# __name__ är "__main__" när filen körs direkt (python -m password_auditor.main)
# men inte när en annan fil importerar den. Då startar programmet bara
# när man faktiskt kör det.
if __name__ == "__main__":
    # main() returnerar ett tal, och sys.exit gör det till programmets exit-kod.
    # Läs den i PowerShell med: echo $LASTEXITCODE
    sys.exit(main())