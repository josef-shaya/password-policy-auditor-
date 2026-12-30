# Password Policy Auditor

## Syfte

Password Policy Auditor är ett Python-program som granskar den lokala lösenordspolicyn i Windows.

Programmet jämför datorns aktuella säkerhetsinställningar med en konfigurerbar säkerhetsbaseline och visar vilka inställningar som uppfyller kraven (PASS) och vilka som inte gör det (FAIL).

Programmet är endast avsett för läsning och rapportering. Det ändrar inte Windows-inställningar och samlar inte in några lösenord.

## Funktioner

- Läser lokal Windows säkerhetspolicy med `secedit`.
- Kontrollerar sex lösenordspolicyinställningar.
- Jämför inställningarna med `config/baseline.json`.
- Visar en rapport med PASS och FAIL.
- Stödjer ett tyst läge (`--quiet`) som endast visar kontroller med FAIL.
- Kontrollerar Windows-miljö och administratörsbehörighet.
- Hanterar felaktig konfiguration med tydliga felmeddelanden.
- Stödjer `--help` och `--version`.

## Systemkrav

- Windows 10 eller Windows 11.
- Python 3.12 eller senare.
- Administratörsbehörighet för att läsa den lokala säkerhetspolicyn.
- Git för att klona projektet.

## Installation

Klona repository:

```powershell
git clone https://github.com/josef-shaya/password-policy-auditor-.git
cd password-policy-auditor-
```

Installera beroenden:

```powershell
python -m pip install -r requirements.txt
```

## Användning

Öppna PowerShell eller VS Code som administratör.

Sätt projektets källkod på Python-sökvägen:

```powershell
$env:PYTHONPATH = "$PWD\src"
```

### Starta granskningen

Visar samtliga kontroller med PASS och FAIL:

```powershell
python -m password_auditor.main
```

### Tyst läge (--quiet)

Visar endast kontroller som fått FAIL. Godkända kontroller och sammanfattningen visas inte. Om inga fel hittas visas ingenting.

```powershell
python -m password_auditor.main --quiet
```

### Visa hjälp

```powershell
python -m password_auditor.main --help
```

### Visa version

```powershell
python -m password_auditor.main --version
```

### Granska mot en egen baseline-fil

```powershell
python -m password_auditor.main --baseline min-baseline.json
```

## Säkerhetsbaseline

Inställningarna finns i `config/baseline.json` och kan anpassas efter organisationens säkerhetskrav.

Följande områden kontrolleras:

1. Minsta lösenordslängd.
2. Lösenordskomplexitet.
3. Lösenordshistorik.
4. Maximal lösenordsålder.
5. Gräns för misslyckade inloggningsförsök.
6. Varaktighet för kontolåsning.

Baseline-filen måste innehålla exakt dessa sex inställningar. Numeriska värden
valideras mot Windows-policyernas stödda intervall: lösenordslängd 1–128,
historik 0–24, maximal lösenordsålder 1–999 dagar, låsningströskel 1–999 och
låsningstid 0–99999 minuter (0 innebär manuell upplåsning av administratör).
`password_complexity` måste vara `true` eller
`false`. En felaktig baseline avbryter körningen med ett tydligt felmeddelande
innan Windows-policy läses.

### Account lockout duration

- A baseline `lockout_duration` of `0` requires an enabled lockout threshold
  and manual unlock by an administrator. A timed unlock fails this check.
- A positive baseline requires an enabled lockout threshold and an automatic
  lockout duration of at least that many minutes. Manual unlock is shown in
  the report and fails the timed requirement.
- If the Windows lockout threshold is `0`, account lockout is disabled and
  the duration check fails regardless of the configured duration.

## Projektstruktur

```text
password-policy-auditor/
├── config/
│   └── baseline.json
├── docs/
│   ├── flowchart.md
│   └── password-policy-audit.png
├── src/
│   └── password_auditor/
│       ├── main.py
│       ├── auditor.py
│       ├── policy_reader.py
│       ├── reporter.py
│       └── validator.py
├── tests/
│   └── test_auditor.py
├── AGENTS.md
├── VISION.md
├── README.md
├── pytest.ini
└── requirements.txt
```

## Tester

Kör automatiserade tester med:

```powershell
pytest -v
```

Tester kontrollerar både godkända och underkända lösenordspolicyer.

## Flaggor

| Flagga | Beskrivning |
|---|---|
| `--help` | Visar användningsinformation |
| `--version` | Visar programmets version |
| `--baseline FIL` | Sökväg till en annan baseline-fil (standard: `config/baseline.json`) |
| `--quiet` | Visar endast kontroller som fått FAIL |

## Flödesschema

Se [docs/flowchart.md](docs/flowchart.md).

## Skärmbild

![Exempel på körning av password policy auditor](docs/password-policy-audit.png)

## Begränsningar

Programmet granskar den lokala Windows lösenordspolicyn. Det granskar inte domänbaserade Group Policy-inställningar eller faktiska användarlösenord.

## Exit-koder

| Kod | Betydelse |
|---|---|
| 0 | Granskningen klar, alla kontroller PASS |
| 1 | Granskningen klar, minst en kontroll FAIL |
| 2 | Felaktig eller saknad konfiguration (baseline) |
| 3 | Fel miljö (inte Windows) |
| 4 | Saknar administratörsbehörighet |
| 5 | Oväntat fel |
