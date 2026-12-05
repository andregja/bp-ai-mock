# CR-0042 – Endringslogg

**Prosess:** Faktura - Godkjenning  **Gren:** `cr/CR-0042`  **Status:** Del A ferdig · Del B venter på Studio

## Hva er endret (forretningsspråk)

- Fakturaer under **75 000 kr** (inkl. mva) godkjennes nå automatisk i SAP. Før var grensen 50 000.
- Fakturaer på **nøyaktig 75 000** går til manuell godkjenning. Regelen er nå «75 000 eller mer», som i bestillingen.
- *(Venter)* Fakturaer fra sperrede leverandører skal alltid til manuell godkjenning. Utvikler gjør dette i Studio etter `studio-instruks.md`.

## Teknisk diff

| Fil | Stage | Før | Etter |
|---|---|---|---|
| `src/processes/faktura-godkjenning.bpprocess` | «Grense manuell godkjenning» (Data) | `50000` | `75000` |
| samme | «Over grense?» (Decision) | `[Beløp] > [Grense manuell godkjenning]` | `[Beløp] >= [Grense manuell godkjenning]` |

Ingen nye stages, ingen endrede lenker, ingen andre roboter berørt.

## Verifisering

| Sjekk | Resultat |
|---|---|
| `bptools.py validate` | 0 feil (2 kjente advarsler: W103 løses av del B, W102 gjelder en annen prosess) |
| TC01–TC05 (logikksimulering) | ✅ OK |
| TC06 sperret leverandør | ❌ Feiler som forventet. Venter på del B |
| **Må testes i BP DEV** | Kjør TC01–TC06 som arbeidskø-saker med syntetiske data mot SAP test |

## Lærdom fra spec-sjekken

En endring av bare grensen ville gitt feil resultat for beløp på nøyaktig 75 000 (TC04 feilet i mellomsteget).
Bestillingen sa «eller mer», men koden brukte `>`.

## Forslag til ny CR

Flytt «Grense manuell godkjenning» til en miljøvariabel, så neste justering ikke krever ny release.
