<!-- GENERERT av tools/bptools.py – ikke rediger for hånd -->
# Faktura - Godkjenning

> Henter fakturaer fra arbeidskø, sjekker beløp og godkjenner i SAP eller sender til manuell godkjenning.

| | |
|---|---|
| Type | Prosess |
| Kildefil | `src/processes/faktura-godkjenning.bpprocess` |
| BP-versjon | 7.4.0.11512 |
| Sider | 2 |
| Stages | 25 |

## Data og konfigurasjon

| Dataelement | Side | Type | Startverdi | Kilde |
|---|---|---|---|---|
| Kønavn | Main Page | text | `Faktura Godkjenning` | Lokal |
| Sak funnet | Main Page | flag | `False` | Lokal |
| Sak ID | Main Page | text |  | Lokal |
| Saksdata | Main Page | collection |  | Lokal |
| Beløp | Behandle faktura | number |  | Lokal |
| Leverandørstatus | Behandle faktura | text |  | Lokal |
| Grense manuell godkjenning | Behandle faktura | number | `75000` | Lokal |
| Godkjenner e-post | Behandle faktura | text | `faktura-godkjenning@firma.no` | **Miljøvariabel** |

## Avhengigheter

| Objekt | Action |
|---|---|
| [Outlook - E-post](../objects/outlook-e-post.md) | Send e-post |
| [SAP - Faktura](../objects/sap-faktura.md) | Godkjenn faktura |
| [SAP - Leverandør](../objects/sap-leverandor.md) | Hent status |
| Work Queues _(innebygd)_ | Get Next Item |
| Work Queues _(innebygd)_ | Mark Completed |
| Work Queues _(innebygd)_ | Mark Exception |

## Side: Main Page

1. **[Start] Start**
2. **[Action] Hent neste sak** — `Work Queues` → **Get Next Item**(Queue Name=[Kønavn]) ⇒ Item Found→[Sak funnet], Item ID→[Sak ID], Data→[Saksdata]
3. **[Decision] Sak funnet?** — Beslutning: `[Sak funnet]`
   - Ja:
      4. **[SubSheet] Behandle faktura** — Kaller side «Behandle faktura»
      5. **[Action] Merk fullført** — `Work Queues` → **Mark Completed**(Item ID=[Sak ID])
      ↪ gå til 2. «Hent neste sak»
   - Nei:
      6. **[End] Slutt**

_Feilhåndtering:_
7. **[Recover] Feil i sak**
8. **[Resume] Fortsett**
9. **[Action] Merk unntak** — `Work Queues` → **Mark Exception**(Item ID=[Sak ID], Exception Reason=ExceptionDetail())
↪ gå til 2. «Hent neste sak»

```mermaid
flowchart TD
  s0(["Start"])
  s1["Hent neste sak"]
  s2{"Sak funnet?"}
  s3[["Behandle faktura"]]
  s4["Merk fullført"]
  s5(["Slutt"])
  s6[/"Feil i sak"/]
  s7[/"Fortsett"/]
  s8["Merk unntak"]
  s0 --> s1
  s1 --> s2
  s2 -->|Ja| s3
  s2 -->|Nei| s5
  s3 --> s4
  s4 --> s1
  s6 --> s7
  s7 --> s8
  s8 --> s1
```

## Side: Behandle faktura

1. **[Start] Start**
2. **[Calculation] Les beløp** — `[Beløp] = [Saksdata.Beløp]`
3. **[Action] Hent leverandørstatus** — `SAP - Leverandør` → **Hent status**(Leverandørnr=[Saksdata.Leverandørnr]) ⇒ Status→[Leverandørstatus]
4. **[Decision] Leverandør sperret?** — Beslutning: `[Leverandørstatus] = "Sperret" OR [Leverandørstatus] = "Midlertidig sperret"`
   - Ja:
      5. **[Action] Send til manuell godkjenning** — `Outlook - E-post` → **Send e-post**(Til=[Godkjenner e-post], Emne="Faktura " & [Saksdata.Fakturanr] & " krever manuell godkjenning")
      6. **[End] Slutt**
   - Nei:
      7. **[Decision] Over grense?** — Beslutning: `[Beløp] >= [Grense manuell godkjenning]`
         - Ja:
            ↪ gå til 5. «Send til manuell godkjenning»
         - Nei:
            8. **[Action] Godkjenn i SAP** — `SAP - Faktura` → **Godkjenn faktura**(Fakturanr=[Saksdata.Fakturanr])
            ↪ gå til 6. «Slutt»

```mermaid
flowchart TD
  s0(["Start"])
  s1["Les beløp"]
  s2["Hent leverandørstatus"]
  s3{"Leverandør sperret?"}
  s4{"Over grense?"}
  s5["Send til manuell godkjenning"]
  s6["Godkjenn i SAP"]
  s7(["Slutt"])
  s0 --> s1
  s1 --> s2
  s2 --> s3
  s3 -->|Ja| s5
  s3 -->|Nei| s4
  s4 -->|Ja| s5
  s4 -->|Nei| s6
  s5 --> s7
  s6 --> s7
```
