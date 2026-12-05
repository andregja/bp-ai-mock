<!-- GENERERT av tools/bptools.py – ikke rediger for hånd -->
# Kunde - Adresseendring

> Oppdaterer kundeadresse i CRM fra arbeidskø og sender bekreftelse på e-post.

| | |
|---|---|
| Type | Prosess |
| Kildefil | `src/processes/kunde-adresseendring.bpprocess` |
| BP-versjon | 7.4.0.11512 |
| Sider | 2 |
| Stages | 14 |

## Data og konfigurasjon

| Dataelement | Side | Type | Startverdi | Kilde |
|---|---|---|---|---|
| Kønavn | Main Page | text | `Kunde Adresseendring` | Lokal |
| Sak funnet | Main Page | flag | `False` | Lokal |
| Sak ID | Main Page | text |  | Lokal |
| Saksdata | Main Page | collection |  | Lokal |

## Avhengigheter

| Objekt | Action |
|---|---|
| CRM - Kunde ⚠️ _(ikke i repo)_ | Oppdater adresse |
| [Outlook - E-post](../objects/outlook-e-post.md) | Send e-post |
| Work Queues _(innebygd)_ | Get Next Item |
| Work Queues _(innebygd)_ | Mark Completed |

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

```mermaid
flowchart TD
  s0(["Start"])
  s1["Hent neste sak"]
  s2{"Sak funnet?"}
  s3[["Oppdater adresse"]]
  s4["Merk fullført"]
  s5(["Slutt"])
  s0 --> s1
  s1 --> s2
  s2 -->|Ja| s3
  s2 -->|Nei| s5
  s3 --> s4
  s4 --> s1
```

## Side: Oppdater adresse

1. **[Start] Start**
2. **[Action] Oppdater i CRM** — `CRM - Kunde` → **Oppdater adresse**(Kundenr=[Saksdata.Kundenr], Adresse=[Saksdata.Ny adresse])
3. **[Action] Send bekreftelse** — `Outlook - E-post` → **Send e-post**(Til=[Saksdata.E-post], Emne="Adressen din er oppdatert")
4. **[End] Slutt**

```mermaid
flowchart TD
  s0(["Start"])
  s1["Oppdater i CRM"]
  s2["Send bekreftelse"]
  s3(["Slutt"])
  s0 --> s1
  s1 --> s2
  s2 --> s3
```

## Funn fra validator

- W102 kaller objekt som ikke finnes i repo («CRM - Kunde»): Kunde - Adresseendring / Oppdater adresse / «Oppdater i CRM»
