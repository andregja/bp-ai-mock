# CR-0042 – Endringslogg

**Prosess:** Faktura - Godkjenning  **Gren:** `cr/CR-0042`  **Status:** Del A ferdig · Del B gjort av AI i XML (demo, uten Studio). Må gjennomgås i Studio før import

## Hva er endret (forretningsspråk)

- Fakturaer under **75 000 kr** (inkl. mva) godkjennes nå automatisk i SAP. Før var grensen 50 000.
- Fakturaer på **nøyaktig 75 000** går til manuell godkjenning. Regelen er nå «75 000 eller mer», som i bestillingen.
- Fakturaer fra leverandører med status **«Sperret»** eller **«Midlertidig sperret»** går alltid til manuell godkjenning, uansett beløp.

## Teknisk diff

| Fil | Stage | Før | Etter |
|---|---|---|---|
| `src/processes/faktura-godkjenning.bpprocess` | «Grense manuell godkjenning» (Data) | `50000` | `75000` |
| samme | «Over grense?» (Decision) | `[Beløp] > [Grense manuell godkjenning]` | `[Beløp] >= [Grense manuell godkjenning]` |

| samme | **Ny** Decision «Leverandør sperret?» (del B, demo) | – | `[Leverandørstatus] = "Sperret" OR [Leverandørstatus] = "Midlertidig sperret"`. Ja → «Send til manuell godkjenning», Nei → «Over grense?» |
| samme | «Hent leverandørstatus» → neste stage | «Over grense?» | «Leverandør sperret?» |
| `tests/faktura-godkjenning/TC07-midlertidig-sperret.json` | Ny test | – | Midlertidig sperret til manuell |

Del B er et avvik fra AGENTS.md (klasse B skal normalt gjøres i Studio), gjort etter uttrykkelig ønske som demo.
Ingen eksisterende `stageid` er endret, ingen stages er flyttet. Ingen andre roboter berørt.

## Verifisering

| Sjekk | Resultat |
|---|---|
| `bptools.py validate` | 0 feil. W103 «Leverandørstatus leses aldri» er borte. W102 gjelder en annen prosess |
| TC01–TC05 (logikksimulering) | ✅ OK |
| TC06 sperret leverandør, TC07 midlertidig sperret | ✅ OK |
| **Må testes i BP DEV** | Åpne prosessen i Studio og sjekk at den nye Decision ser riktig ut på lerretet (plassert på x=135, y=15). Kjør TC01–TC07 som arbeidskø-saker med syntetiske data mot SAP test |

## Lærdom fra spec-sjekken

En endring av bare grensen ville gitt feil resultat for beløp på nøyaktig 75 000 (TC04 feilet i mellomsteget).
Bestillingen sa «eller mer», men koden brukte `>`.

## Forslag til ny CR

Flytt «Grense manuell godkjenning» til en miljøvariabel, så neste justering ikke krever ny release.
