<!-- GENERERT av tools/bptools.py – ikke rediger for hånd -->
# SAP - Leverandør

> Leverandøroppslag i SAP GUI.

| | |
|---|---|
| Type | Objekt (VBO) |
| Kildefil | `src/objects/sap-leverandor.bpobject` |
| BP-versjon | 7.4.0.11512 |
| Sider | 3 |
| Stages | 11 |

## Applikasjonsmodell

Applikasjon: `C:\Program Files\SAP\saplogon.exe`

| Element | Attributter i bruk |
|---|---|
| Leverandørnr felt | WindowText=`Leverandørnr felt`, ClassName=`Edit` |
| Status felt | WindowText=`Status felt`, ClassName=`Edit` |
| Søk knapp | WindowText=`Søk knapp`, ClassName=`Edit` |

## Actions (publiserte sider)

### Hent status

- **Input:** Leverandørnr
- **Output:** Status
- **Brukes av:** [Faktura - Godkjenning](../processes/faktura-godkjenning.md) («Behandle faktura»)

## Data og konfigurasjon

| Dataelement | Side | Type | Startverdi | Kilde |
|---|---|---|---|---|
| Leverandørnr | Hent status | text |  | Lokal |
| Status | Hent status | text |  | Lokal |

## Side: Initialise

1. **[Start] Start**
2. **[End] Slutt**

```mermaid
flowchart TD
  s0(["Start"])
  s1(["Slutt"])
  s0 --> s1
```

## Side: Clean Up

1. **[Start] Start**
2. **[End] Slutt**

```mermaid
flowchart TD
  s0(["Start"])
  s1(["Slutt"])
  s0 --> s1
```

## Side: Hent status

1. **[Start] Start** — Input: Leverandørnr
2. **[Write] Write Leverandørnr felt** — skriv `[Leverandørnr]` til element «Leverandørnr felt»
3. **[Navigate] Navigate Søk knapp** — Press på «Søk knapp»
4. **[Read] Read Status felt** — les «Status felt» (GetText) til [Status]
5. **[End] Slutt** — Output: Status

```mermaid
flowchart TD
  s0(["Start"])
  s1["Write Leverandørnr felt"]
  s2["Navigate Søk knapp"]
  s3["Read Status felt"]
  s4(["Slutt"])
  s0 --> s1
  s1 --> s2
  s2 --> s3
  s3 --> s4
```
