# CR-0042 – Instruks til utvikler i Blue Prism Studio (klasse B)

**Prosess:** Faktura - Godkjenning → side **Behandle faktura**

> **Demo-status (2026-12-06):** steg 2–4 er gjort av AI direkte i XML på grenen `cr/CR-0042`. Bruk stegene som
> sjekkliste i Studio. Gjenstår: steg 5 (valgfritt), kontroll av plassering på lerretet, eksport og test i DEV.

1. Åpne prosessen i Studio på DEV. Importer først grenen `cr/CR-0042` (klasse A-endringene er allerede gjort).
2. Fjern lenken **«Hent leverandørstatus» → «Over grense?»**.
3. Legg til en **Decision** mellom dem:
   - Navn: `Leverandør sperret?`
   - Uttrykk: `[Leverandørstatus] = "Sperret" OR [Leverandørstatus] = "Midlertidig sperret"`
4. Koble:
   - «Hent leverandørstatus» → «Leverandør sperret?»
   - **Ja** → «Send til manuell godkjenning» (eksisterende stage)
   - **Nei** → «Over grense?»
5. Valgfritt, anbefalt: endre emnet i «Send til manuell godkjenning» så godkjenneren ser årsaken.
   Krever et nytt dataelement «Årsak». Ta det i samme økt hvis fagansvarlig ønsker det.
6. Lagre, eksporter, og kjør `python tools/bptools.py all` og `python tools/bptools.py test` på grenen.
   **TC06 skal da bli grønn.** Commit med meldingen `CR-0042: sperret leverandør til manuell godkjenning`.

Forventet flyt etterpå:

```mermaid
flowchart TD
  A["Hent leverandørstatus"] --> S{"Leverandør sperret?"}
  S -->|Ja| M["Send til manuell godkjenning"]
  S -->|Nei| G{"Over grense?<br/>[Beløp] >= [Grense]"}
  G -->|Ja| M
  G -->|Nei| SAP["Godkjenn i SAP"]
```
