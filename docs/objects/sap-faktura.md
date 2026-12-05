<!-- GENERERT av tools/bptools.py – ikke rediger for hånd -->
# SAP - Faktura

> Fakturahandlinger i SAP GUI.

| | |
|---|---|
| Type | Objekt (VBO) |
| Kildefil | `src/objects/sap-faktura.bpobject` |
| BP-versjon | 7.4.0.11512 |
| Sider | 3 |
| Stages | 9 |

## Applikasjonsmodell

Applikasjon: `C:\Program Files\SAP\saplogon.exe`

| Element | Attributter i bruk |
|---|---|
| Fakturanr felt | WindowText=`Fakturanr felt`, ClassName=`Edit` |
| Godkjenn knapp | WindowText=`Godkjenn knapp`, ClassName=`Edit` |

## Actions (publiserte sider)

### Godkjenn faktura

- **Input:** Fakturanr
- **Output:** –
- **Brukes av:** [Faktura - Godkjenning](../processes/faktura-godkjenning.md) («Behandle faktura»)

## Data og konfigurasjon

| Dataelement | Side | Type | Startverdi | Kilde |
|---|---|---|---|---|
| Fakturanr | Godkjenn faktura | text |  | Lokal |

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

## Side: Godkjenn faktura

1. **[Start] Start** — Input: Fakturanr
2. **[Write] Write Fakturanr felt** — skriv `[Fakturanr]` til element «Fakturanr felt»
3. **[Navigate] Navigate Godkjenn knapp** — Press på «Godkjenn knapp»
4. **[End] Slutt**

```mermaid
flowchart TD
  s0(["Start"])
  s1["Write Fakturanr felt"]
  s2["Navigate Godkjenn knapp"]
  s3(["Slutt"])
  s0 --> s1
  s1 --> s2
  s2 --> s3
```
