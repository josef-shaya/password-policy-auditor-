# Password Policy Auditor – Flowchart

```mermaid
flowchart TD
    A([Start]) --> B[Starta programmet]
    B --> C{Windows?}
    C -- Nej --> D[Visa felmeddelande]
    D --> Z([Avsluta])
    C -- Ja --> E{Administratör?}
    E -- Nej --> F[Visa behörighetsfel]
    F --> Z
    E -- Ja --> G[Läs baseline.json]
    G --> H{Giltig JSON?}
    H -- Nej --> I[Visa konfigurationsfel]
    I --> Z
    H -- Ja --> J[Exportera Windows-policy med secedit]
    J --> K[Läs policyinställningar]
    K --> L[Jämför med säkerhetsbaseline]
    L --> M[Skapa PASS och FAIL-resultat]
    M --> N[Visa rapport]
    N --> Z