"""
policy_reader.py - hämtar datorns verkliga lösenordspolicy från Windows.

Windows har ett inbyggt verktyg, secedit, som kan exportera den lokala
säkerhetspolicyn till en fil. Den här filen kör verktyget, läser filen
och ger tillbaka inställningarna som en dictionary.

Programmet ändrar ingenting i Windows. Det bara exporterar och läser.
"""

import subprocess   # Låter Python köra andra program (här: secedit)
import tempfile     # Skapar tillfälliga mappar och filer som städas bort
from pathlib import Path  # Hanterar filsökvägar


def read_windows_policy():
    """
    Exporterar Windows lokala säkerhetspolicy
    och läser inställningarna från exportfilen.

    Returnerar en dictionary, t.ex. {"MinimumPasswordLength": "12", ...}.
    Alla värden är text (strängar), de görs inte om till siffror här.
    """

    try:
        # Skapar en tillfällig mapp. När "with"-blocket slutar raderas mappen
        # automatiskt, även om ett fel uppstår. Policyn blir alltså inte kvar på disken.
        with tempfile.TemporaryDirectory() as temp_dir:
            policy_file = Path(temp_dir) / "policy.inf"  # Filen secedit ska skriva till

            # Kör: secedit /export /cfg <fil> /quiet
            result = subprocess.run(
                [
                    "secedit",
                    "/export",          # Exportera policyn
                    "/cfg",             # ...till den här konfigurationsfilen
                    str(policy_file),
                    "/quiet"            # Dölj utskrift
                ],
                capture_output=True,    # Fånga utskriften i stället för att visa den
                text=True,              # Hantera utskriften som text
                timeout=30              # Avbryt om det tar mer än 30 sekunder
            )
            # Argumenten skickas som en lista och utan shell=True. Då tolkas
            # inget som ett skalkommando, vilket är säkrare.

            # Returkod 0 betyder att secedit lyckades. Allt annat är ett fel.
            if result.returncode != 0:
                raise RuntimeError(
                    "Kunde inte exportera Windows säkerhetspolicy."
                )

            # Extra kontroll: filen ska finnas även om secedit sa att det gick bra.
            # OBS: FileNotFoundError är en sorts OSError, så den fångas längst
            # ner och blir ett RuntimeError (exit 3 i main.py).
            if not policy_file.exists():
                raise FileNotFoundError(
                    "Windows skapade ingen policyfil."
                )

            settings = {}  # Här samlas alla inställningar (nyckel -> värde)

            # secedit skriver filen i UTF-16, så den måste läsas med samma kodning.
            # splitlines() delar texten i en lista med rader.
            for line in policy_file.read_text(
                encoding="utf-16"
            ).splitlines():

                line = line.strip()  # Tar bort mellanslag i början och slutet

                # Rader som innehåller inställningar ser ut så här: Nyckel = värde
                if "=" in line:
                    # split("=", 1) delar bara vid FÖRSTA likhetstecknet,
                    # så ett värde som själv innehåller = inte förstörs.
                    key, value = line.split("=", 1)
                    settings[key.strip()] = value.strip()

            return settings  # Skickas vidare till auditor.py och sedan validator.py

    except subprocess.TimeoutExpired:
        # secedit tog mer än 30 sekunder.
        raise RuntimeError(
            "Exporten av säkerhetspolicyn tog för lång tid."
        )

    except OSError as error:
        # Filfel, eller att secedit inte kunde startas alls.
        # "from error" sparar det ursprungliga felet som orsak.
        raise RuntimeError(
            f"Fel vid läsning av säkerhetspolicyn: {error}"
        ) from error