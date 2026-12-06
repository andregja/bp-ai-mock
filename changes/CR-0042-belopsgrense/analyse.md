# CR-0042 – Konsekvensanalyse og spec-sjekk

_Skrevet av AI-agent 2026-12-05, gjennomgått av: ______

## 1. Berørte elementer

| Prosess / objekt | Side | Stage | Hva |
|---|---|---|---|
| Faktura - Godkjenning | Behandle faktura | «Grense manuell godkjenning» (Data) | Startverdi `50000` |
| Faktura - Godkjenning | Behandle faktura | «Over grense?» (Decision) | Uttrykk `[Beløp] > [Grense manuell godkjenning]` |
| Faktura - Godkjenning | Behandle faktura | «Hent leverandørstatus» (Action) | Henter `Status` til `[Leverandørstatus]`, men verdien **brukes aldri** (validator W103) |

**Andre roboter:** ingen. `SAP - Leverandør → Hent status` og `SAP - Faktura → Godkjenn faktura` brukes bare av denne prosessen.
`Outlook - E-post → Send e-post` deles med *Kunde - Adresseendring*, men objektet endres ikke
(kilde: `docs/avhengigheter.md`).

## 2. Spec-sjekk: funn

| # | Funn | Konsekvens | Status |
|---|---|---|---|
| 1 | Bestillingen sier «75 000 **eller mer**», men dagens logikk bruker `>`. Bare å endre grensen ville gitt feil resultat for nøyaktig 75 000. | Endre også operatoren til `>=` | ✅ Avklart: ≥ |
| 2 | Inkl. eller ekskl. mva er ikke oppgitt. Roboten leser `Saksdata.Beløp`, og vi kan ikke se fra XML-en hva feltet inneholder. | Ingen endring hvis inkl. mva | ✅ Avklart: inkl. mva |
| 3 | «Dette har vi trodd at roboten gjorde allerede»: roboten **henter** leverandørstatus, men bruker den ikke. Antakelig en halvferdig tidligere endring. | Ny logikk trengs (klasse B) | ✅ Bekreftet |
| 4 | Hvilke statusverdier betyr «sperret»? | Bestemmer uttrykket i ny Decision | ✅ Avklart: «Sperret» og «Midlertidig sperret» |
| 5 | Grensen ligger som **lokalt dataelement**, ikke miljøvariabel. Neste endring krever da ny release. | Anbefaling: flytt til miljøvariabel (egen CR, krever oppsett i System Manager) | 💡 Forslag |
| 6 | Ønsket driftsdato er 1.1.2027. | Release må planlegges i Release Manager. Ingen datologikk i roboten. | ℹ️ |

## 3. Endringsklasse

| Del | Klasse | Utføres av |
|---|---|---|
| Ny grense: startverdi 50000 → 75000 | **A** | AI, direkte i `src/` |
| Operator `>` → `>=` | **A** | AI, direkte i `src/` |
| Ny Decision «Leverandør sperret?» før beløpssjekken | **B** | Utvikler i Studio, se `studio-instruks.md` |

## 4. Risiko

- **Lav** for del A: to verdier i én stage hver, ingen strukturendring, og validatoren er grønn.
- **Middels** for del B: ny gren i flyten. Hvis SAP returnerer en ukjent status, går fakturaen videre til beløpssjekk som i dag.
- Fakturaer mellom 50 000 og 74 999 vil **ikke lenger** gå til manuell kontroll. Fagansvarlig har bekreftet at dette er ønsket.
