<!-- GENERERT av tools/bptools.py – ikke rediger for hånd -->
# Outlook - E-post

> Sender e-post via Outlook.

| | |
|---|---|
| Type | Objekt (VBO) |
| Kildefil | `src/objects/outlook-e-post.bpobject` |
| BP-versjon | 7.4.0.11512 |
| Sider | 4 |
| Stages | 20 |

## Applikasjonsmodell

Applikasjon: `C:\Program Files\Microsoft Office\OUTLOOK.EXE`

| Element | Attributter i bruk |
|---|---|
| Emne felt | WindowText=`Emne felt`, ClassName=`Edit` |
| Send knapp | WindowText=`Send knapp`, ClassName=`Edit` |
| Til felt | WindowText=`Til felt`, ClassName=`Edit` |

## Actions (publiserte sider)

### Send e-post

- **Input:** Til, Emne
- **Output:** –
- **Brukes av:** [Faktura - Godkjenning](../processes/faktura-godkjenning.md) («Behandle faktura»)

### Send e-post med tekst

- **Input:** Til, Emne, Tekst
- **Output:** –
- **Brukes av:** [Kunde - Adresseendring](../processes/kunde-adresseendring.md) («Send e-post til kunde»)

## Data og konfigurasjon

| Dataelement | Side | Type | Startverdi | Kilde |
|---|---|---|---|---|
| Til | Send e-post med tekst | text |  | Lokal |
| Emne | Send e-post med tekst | text |  | Lokal |
| Tekst | Send e-post med tekst | text |  | Lokal |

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

## Side: Send e-post

1. **[Start] Start** — Input: Til, Emne
2. **[Write] Write Til felt** — skriv `[Til]` til element «Til felt»
3. **[Write] Write Emne felt** — skriv `[Emne]` til element «Emne felt»
4. **[Navigate] Navigate Send knapp** — Press på «Send knapp»
5. **[End] Slutt**

```mermaid
flowchart TD
  s0(["Start"])
  s1["Write Til felt"]
  s2["Write Emne felt"]
  s3["Navigate Send knapp"]
  s4(["Slutt"])
  s0 --> s1
  s1 --> s2
  s2 --> s3
  s3 --> s4
```

## Side: Send e-post med tekst

1. **[Start] Start** — Input: Til, Emne, Tekst
2. **[Write] Write Til felt** — skriv `[Til]` til element «Til felt»
3. **[Write] Write Emne felt** — skriv `[Emne]` til element «Emne felt»
4. **[Navigate] Navigate Send knapp** — Press på «Send knapp»
5. **[End] Slutt**

```mermaid
flowchart TD
  s0(["Start"])
  s1["Write Til felt"]
  s2["Write Emne felt"]
  s3["Navigate Send knapp"]
  s4(["Slutt"])
  s0 --> s1
  s1 --> s2
  s2 --> s3
  s3 --> s4
```

## Funn fra validator

- W103 dataelement leses aldri (hentes/settes men brukes ikke): Outlook - E-post / Send e-post med tekst / «Tekst»
