# Blue Prism + AI: mockup av vedlikeholdsflyt

Et fungerende miniatyr-oppsett som viser hvordan 150 Blue Prism-roboter kan vedlikeholdes med Git og AI-agenter
(Claude Code / GitHub Copilot). **Alle data er oppdiktet.** XML-formatet er en tilnærming og må verifiseres mot en ekte 7.4-eksport.

## Hele flyten

```
 Blue Prism DEV ──(natt)──► export/Export-BluePrism.ps1 ──► raw-export/ (rå XML, én linje, CRLF, kamera-støy)
                                                               │  bptools normalize
                                                               ▼
                                          src/  (ryddet XML, én fil per prosess/objekt) ──► Git (main)
                                                               │  bptools all
                                                               ▼
                                          docs/ (lesbar flyt, Mermaid, avhengighetskart) + validering
 Endringsønske ──► gren cr/CR-xxxx ──► AI: analyse + spec-sjekk ► tester ► endring ► validering ► endringslogg
                                                               │
                                                     PR + menneskelig review ──► import DEV ──► Release Manager
```

## Hva du finner hvor

| Fil / mappe | Hva det viser |
|---|---|
| [`AGENTS.md`](AGENTS.md) | **Instruksen til AI-en:** XML-struktur, navnekonvensjoner, hva den får endre (klasse A/B/C), arbeidsflyt |
| `CLAUDE.md`, `.github/copilot-instructions.md` | Peker begge til AGENTS.md, så samme instruks gjelder for begge verktøyene |
| `.claude/commands/endring.md`, `.github/prompts/endring.prompt.md` | `/endring CR-0042` i Claude Code eller Copilot Chat kjører hele flyten |
| [`export/Export-BluePrism.ps1`](export/Export-BluePrism.ps1) | Nattlig eksport fra BP-databasen eller AutomateC, med commit |
| [`tools/bptools.py`](tools/bptools.py) | `normalize`, `validate`, `docs`, `test`. Bare standard Python |
| [`docs/README.md`](docs/README.md) | Generert robotkatalog |
| [`docs/processes/faktura-godkjenning.md`](docs/processes/faktura-godkjenning.md) | Eksempel på generert dokumentasjon: data, avhengigheter, lesbar flyt, flytdiagram, validatorfunn |
| [`docs/avhengigheter.md`](docs/avhengigheter.md) | Hvem bruker hvilken object-action og miljøvariabel, til konsekvensanalyse |
| `tests/` | Testcaser som JSON: saksdata, stubber for objekter, forventet utfall |

## Eksempel på en endring: CR-0042 (gren `cr/CR-0042`)

```bash
git switch cr/CR-0042
ls changes/CR-0042-belopsgrense/      # bestilling → analyse → studio-instruks → endringslogg
git diff main -- src/                 # hele XML-endringen: 2 linjer
python3 tools/bptools.py test         # TC01–05 OK, TC06 feiler til Studio-endringen er gjort
```

Dette viser demoen:
1. **Spec-sjekken fant en feil i bestillingen.** Bestillingen sa «75 000 *eller mer*», men koden brukte `>`.
   Med bare grensen endret feilet TC04 for beløp på nøyaktig 75 000.
2. **Validatoren fant en halvferdig gammel endring.** Leverandørstatus hentes fra SAP, men brukes aldri
   (W103). Det var derfor «vi trodde roboten gjorde det allerede».
3. **Klasseinndelingen.** Verdiendringer gjør AI-en i XML. Ny flyt får utvikleren som steg-for-steg-instruks i Studio,
   og testen (TC06) holder styr på at den gjenstår.

## Prøv selv

```bash
python3 demo/build_mock_export.py      # lager "rå eksport" (erstatter Blue Prism)
python3 tools/bptools.py normalize     # raw-export/ -> src/
python3 tools/bptools.py all           # valider + generer docs/
python3 tools/bptools.py test          # logikksimulering
claude  →  /endring CR-0043            # skriv en ny bestilling i changes/CR-0043-*/bestilling.md først
```

## Mock eller ekte

| Del | Status |
|---|---|
| Normalisering, dokumentasjon, avhengighetskart, validator | Fungerer, men må tilpasses det ekte 7.4-formatet |
| Eksportskript | Skisse. Tabell- og kolonnenavn og AutomateC-switcher må verifiseres |
| `bptools test` | Forenklet tolk som fanger **logikkfeil** før import. Erstatter ikke testkjøring i BP DEV |
| Neste nivå | Automatisk import til DEV (`AutomateC /import`) og kjøring av testsaker via arbeidskø, med resultat lest fra sesjonsloggen |
