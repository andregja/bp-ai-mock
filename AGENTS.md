# AGENTS.md – Blue Prism-repo for robotvedlikehold

Instruks for AI-agenter (Claude Code, GitHub Copilot m.fl.) som jobber i dette repoet.
Les hele filen før du gjør noe.

## Hva repoet er

Speil av Blue Prism Enterprise 7.4 (DEV), eksportert hver natt med `export/Export-BluePrism.ps1`.
Én fil per prosess og objekt, ryddet så diffene blir lesbare. **Blue Prism er fortsatt fasiten.**
Endringer her importeres til DEV via `AutomateC` og går videre i Release Manager som i dag.

| Mappe | Innhold | Hvem skriver |
|---|---|---|
| `raw-export/` | Rå eksport fra BP (gitignorert) | Eksportjobb |
| `src/processes/*.bpprocess` | Prosesser, normalisert XML | Eksportjobb + **du** (kun tillatte endringer, se under) |
| `src/objects/*.bpobject` | Objekter (VBO-er), normalisert XML | Eksportjobb + **du** |
| `config/miljovariabler.<miljø>.json` | Miljøvariabler per miljø | Eksportjobb |
| `docs/` | **Generert** dokumentasjon og avhengighetskart | `bptools.py docs`. Aldri for hånd |
| `tests/<prosess>/*.json` | Testcaser per prosess | Du + utvikler |
| `changes/CR-xxxx-*/` | Én mappe per endringsønske | Du + utvikler |
| `tools/bptools.py` | Rydding, dokumentasjon, validering og testing | – |

## Slik leser du Blue Prism-XML

- `<process>` er rotelementet. Objekter har `type="object"`.
- `<subsheet subsheetid=…>` er en side. Stages **uten** `<subsheetid>` ligger på hovedsiden
  (`Main Page` i prosesser, `Initialise` i objekter). Publiserte sider i objekter er *actions*.
- `<stage stageid=… name=… type=…>`: flyten går via `<onsuccess>`, eller `<ontrue>`/`<onfalse>` for Decision.
  Verdiene er `stageid`-er. **En lenke må peke til en stage på samme side.**
- Vanlige typer: `Start`, `End`, `Action` (kaller objekt: `<resource object action>`), `Decision`
  (`<decision expression>`), `Calculation` (`<calculation expression stage=mål>`), `SubSheet`
  (`<processid>` = side-ID), `Data`/`Collection` (variabler), `Recover`/`Resume`/`Exception` (feilhåndtering),
  i objekter også `Read`/`Write`/`Navigate`/`Wait` mot elementer i `<appdef>`.
- Data-stage med `<exposure>Environment</exposure>` får verdien fra en **miljøvariabel** i BP. Startverdien i XML brukes ikke.
- Uttrykk: `[Dataelement]`, `[Collection.Felt]`, `"tekst"`, `&` for å slå sammen tekst, `=`, `<>`, `AND`, `OR`.
- `displayx`/`displayy` er plassering på lerretet. Ikke flytt eksisterende stages.

> ⚠️ Formatbeskrivelsen er rekonstruert og må verifiseres mot ekte 7.4-eksport. Oppdater denne seksjonen ved avvik.

## Navnekonvensjoner (TILPASS TIL DERES STANDARD)

- Prosesser: `<Domene> - <Handling>`, f.eks. `Faktura - Godkjenning`.
- Objekter: `<Applikasjon> - <Område>`, f.eks. `SAP - Faktura`. Én applikasjon per objekt.
- Decision-stages formuleres som spørsmål med `?`. Stages navngis med verb (`Hent …`, `Merk …`).
- Forretningsgrenser og adresser skal ligge i **miljøvariabler** eller navngitte dataelementer,
  aldri som tall eller tekst direkte i uttrykk (lint L201/L202).
- Arbeidskø-mønster: `Get Next Item`, så egen side for saksbehandling, så `Mark Completed`. Feil fanges med Recover/Resume og `Mark Exception`.

## Endringsklasser: hva du har lov til å gjøre

| Klasse | Eksempler | Hva du gjør |
|---|---|---|
| **A – rediger direkte i XML** | Startverdi på dataelement, uttrykk i Decision/Calculation, input-uttrykk på Action, tekst og narrative, attributtverdi på element i applikasjonsmodellen | Endre i `src/`, kjør validering og dokumentasjon |
| **B – instruks til Studio** | Nye stages, ny flyt, nye sider, nye actions, endret input/output-signatur | Skriv `studio-instruks.md` med steg-for-steg-oppskrift for utvikler. **Ikke** rediger XML |
| **C – aldri** | Credentials, produksjonsmiljø, sletting av prosesser/objekter, endring av `stageid`, endring i `docs/` for hånd | Stopp og si fra |

Er du i tvil, velg B.

## Arbeidsflyt for et endringsønske (CR)

1. **Forstå.** Les `changes/CR-xxxx-*/bestilling.md`. Finn berørte prosesser og objekter via `docs/avhengigheter.md` og `grep` i `src/`.
2. **Konsekvensanalyse og spec-sjekk.** Skriv `changes/CR-xxxx-*/analyse.md` med:
   berørte stages (prosess / side / stage), andre roboter som deler objektet,
   **motsigelser og uklarheter i bestillingen** (f.eks. `>` vs `≥`, inkl./ekskl. mva),
   endringsklasse (A/B) per del, og risiko.
   Er bestillingen uklar: skriv spørsmålene og **stopp før steg 3**.
3. **Tester først.** Legg til eller oppdater `tests/<prosess>/*.json` slik at de beskriver ønsket oppførsel.
4. **Endre.** Klasse A: rediger `src/`. Klasse B: skriv `studio-instruks.md`.
5. **Verifiser.** Kjør:
   ```
   python tools/bptools.py all     # validering + dokumentasjon, må gi 0 feil
   python tools/bptools.py test    # logikksimulering mot testcasene
   ```
   Tester som venter på en Studio-endring (klasse B) skal feile til den er gjort. Si det tydelig.
6. **Dokumenter.** Skriv `changes/CR-xxxx-*/endringslogg.md`: hva er endret, hvorfor, hvordan det er testet,
   hva som gjenstår, og en forklaring av diffen på forretningsspråk. Ta med teksten i PR-beskrivelsen.

## Regler

- Arbeid alltid på en gren `cr/CR-xxxx`. Aldri direkte på `main`.
- Ingen persondata i testcaser. Bruk syntetiske data (`TEST-…`).
- `bptools.py test` er en *logikksimulering*. Den erstatter ikke testkjøring i Blue Prism DEV.
  Skriv i endringsloggen hva som må testes i BP.
- Ikke finn på objekter, actions eller elementer. Bruk bare det som finnes i `src/`, ellers spør.
