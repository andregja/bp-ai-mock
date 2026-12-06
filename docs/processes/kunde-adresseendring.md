<!-- GENERERT av tools/bptools.py – ikke rediger for hånd -->
# Kunde - Adresseendring

> Oppdaterer kundeadresse i CRM fra arbeidskø og sender bekreftelse på e-post.

| | |
|---|---|
| Type | Prosess |
| Kildefil | `src/processes/kunde-adresseendring.bpprocess` |
| BP-versjon | 7.4.0.11512 |
| Sider | 3 |
| Stages | 26 |

## Data og konfigurasjon

| Dataelement | Side | Type | Startverdi | Kilde |
|---|---|---|---|---|
| Kønavn | Main Page | text | `Kunde Adresseendring` | Lokal |
| Sak funnet | Main Page | flag | `False` | Lokal |
| Sak ID | Main Page | text |  | Lokal |
| Saksdata | Main Page | collection |  | Lokal |
| E-posttekst | Main Page | text |  | Lokal |

## Avhengigheter

| Objekt | Action |
|---|---|
| CRM - Kunde ⚠️ _(ikke i repo)_ | Oppdater adresse |
| [Outlook - E-post](../objects/outlook-e-post.md) | Send e-post med tekst |
| Work Queues _(innebygd)_ | Get Next Item |
| Work Queues _(innebygd)_ | Mark Completed |
| Work Queues _(innebygd)_ | Mark Exception |

## Side: Main Page

1. **[Start] Start**
2. **[Action] Hent neste sak** — `Work Queues` → **Get Next Item**(Queue Name=[Kønavn]) ⇒ Item Found→[Sak funnet], Item ID→[Sak ID], Data→[Saksdata]
3. **[Decision] Sak funnet?** — Beslutning: `[Sak funnet]`
   - Ja:
      4. **[SubSheet] Oppdater adresse** — Kaller side «Oppdater adresse»
      5. **[Action] Merk fullført** — `Work Queues` → **Mark Completed**(Item ID=[Sak ID])
      ↪ gå til 2. «Hent neste sak»
   - Nei:
      6. **[End] Slutt**

_Feilhåndtering:_
7. **[Recover] Feil i sak**
8. **[Resume] Fortsett**
9. **[Action] Merk unntak** — `Work Queues` → **Mark Exception**(Item ID=[Sak ID], Exception Reason="CRM-oppdatering feilet: " & ExceptionDetail())
↪ gå til 2. «Hent neste sak»

```mermaid
flowchart TD
  s0(["Start"])
  s1["Hent neste sak"]
  s2{"Sak funnet?"}
  s3[["Oppdater adresse"]]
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

## Side: Oppdater adresse

1. **[Start] Start**
2. **[Action] Oppdater i CRM** — `CRM - Kunde` → **Oppdater adresse**(Kundenr=[Saksdata.Kundenr], Adresse=[Saksdata.Ny adresse])
3. **[Decision] Har kunden e-post?** — Beslutning: `Trim([Saksdata.E-post]) <> ""`
   - Ja:
      4. **[SubSheet] Send e-post til kunde** — Kaller side «Send e-post til kunde»
      5. **[End] Slutt**
   - Nei:
      ↪ gå til 5. «Slutt»

```mermaid
flowchart TD
  s0(["Start"])
  s1["Oppdater i CRM"]
  s2(["Slutt"])
  s3{"Har kunden e-post?"}
  s4[["Send e-post til kunde"]]
  s0 --> s1
  s1 --> s3
  s3 -->|Ja| s4
  s3 -->|Nei| s2
  s4 --> s2
```

## Side: Send e-post til kunde

1. **[Start] Start**
2. **[Calculation] Lag e-posttekst** — `[E-posttekst] = "Hei," & Chr(13) & Chr(10) & "" & Chr(13) & Chr(10) & "Vi har oppdatert adressen din. Ny adresse er:" & Chr(13) & Chr(10) & [Saksdata.Ny adresse] & Chr(13) & Chr(10) & "" & Chr(13) & Chr(10) & "Stemmer ikke dette, ta kontakt med oss." & Chr(13) & Chr(10) & "" & Chr(13) & Chr(10) & "Hilsen Kundeservice"`
3. **[Action] Send bekreftelse** — `Outlook - E-post` → **Send e-post med tekst**(Til=[Saksdata.E-post], Emne="Adressen din er oppdatert", Tekst=[E-posttekst])
4. **[End] Slutt**

_Feilhåndtering:_
5. **[Recover] Feil ved e-post**
6. **[Resume] Fortsett**
↪ gå til 4. «Slutt»

```mermaid
flowchart TD
  s0(["Start"])
  s1["Lag e-posttekst"]
  s2["Send bekreftelse"]
  s3(["Slutt"])
  s4[/"Feil ved e-post"/]
  s5[/"Fortsett"/]
  s0 --> s1
  s1 --> s2
  s2 --> s3
  s4 --> s5
  s5 --> s3
```

## Funn fra validator

- W102 kaller objekt som ikke finnes i repo («CRM - Kunde»): Kunde - Adresseendring / Oppdater adresse / «Oppdater i CRM»
