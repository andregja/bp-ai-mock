# CR-0043 – Endringslogg

**Prosess:** Kunde - Adresseendring  **Objekt:** Outlook - E-post  **Gren:** `cr/CR-0043`
**Status:** DEMO – klasse B gjort av AI i XML etter uttrykkelig ønske, som test av hvor langt det går uten Studio.
**Ikke importer til BP DEV** før en utvikler har gått gjennom prosessen i Studio og løst de to Note-stagene merket «STUDIO:».

## Hva er endret (forretningsspråk)

Logikken er bygget i XML (avvik fra AGENTS.md klasse B, gjort som demo). Når utvikler har fullført det som gjenstår, skjer dette:

- Hvis oppdateringen i CRM feiler, merkes saken som **unntak** i køen med teksten «CRM-oppdatering feilet: …». Roboten går videre til neste sak.
- Kunden får **ikke** bekreftelse når CRM-oppdateringen har feilet.
- E-posten til kunden får en **tekst** med den nye adressen.
- Saker med tom e-postadresse (også bare mellomrom) oppdateres i CRM, men det sendes ingen e-post.
- Hvis CRM går bra, men e-posten feiler, er saken **fullført**, og e-postfeilen noteres på saken (se åpne punkter).
- Fakturaroboten er ikke berørt. Den bruker fortsatt den eksisterende `Send e-post`.

## Teknisk diff

| Fil | Endring |
|---|---|
| `tests/kunde-adresseendring/TC01-oppdater.json` | Forventer nå `Send e-post med tekst` og at `Send e-post` ikke brukes |
| `tests/kunde-adresseendring/TC02`–`TC05` | Nye: ingen e-post, bare mellomrom, CRM feiler, e-post feiler |
| `tools/bptools.py` | Simulatoren støtter nå Recover per side, stub som kaster unntak (`__unntak`), `Trim()` og testfeltet `begrunnelse_inneholder` |
| `src/processes/kunde-adresseendring.bpprocess` | Hovedside: ny Recover «Feil i sak» → Resume → «Merk unntak» (`"CRM-oppdatering feilet: " & ExceptionDetail()`). Side «Oppdater adresse»: gamle «Send bekreftelse» fjernet, ny Decision «Har kunden e-post?» (`Trim([Saksdata.E-post]) <> ""`) og SubSheet. Ny side «Send e-post til kunde» med Calculation for teksten, kall til `Send e-post med tekst` og egen Recover. Nytt dataelement «E-posttekst». Ingen eksisterende `stageid` er endret |
| `src/objects/outlook-e-post.bpobject` | Ny publisert side «Send e-post med tekst»: kopi av «Send e-post» med ny input «Tekst». **Mangler Write til tekstfeltet** (element må spys). `Send e-post` er uendret |
| `docs/` | Regenerert av `bptools.py docs` |

`bptools.py` har også fått `Chr()`. Endringen i `bptools.py` er ny funksjonalitet i testverktøyet, ikke bare for denne CR-en. Den bør gjennomgås separat.

## Verifisering

| Sjekk | Resultat |
|---|---|
| `bptools.py all` | 0 feil, 3 advarsler. Ny: W103 «Tekst» i `Send e-post med tekst`, som er riktig, siden Write-stagen mangler. Kjente: W103 faktura og W102 `CRM - Kunde` |
| Faktura-testene på denne grenen (TC01, TC02) | ✅ OK |
| Adresseendring TC01–TC05 | ✅ OK (logikksimulering). Objektet stubbes, så testene **ser ikke** at e-posten mangler tekst |
| **Må testes i BP DEV** | Kjør de fem sakene som arbeidskø-saker med syntetiske data (`TEST-…`): normal sak, uten e-post, bare mellomrom, CRM feiler, e-post feiler. Sjekk også at fakturaroboten fortsatt sender e-post som før |

## Åpne punkter

0. **Tekstfeltet i Outlook-objektet** er ikke skrevet til. Kunden får e-post uten tekst til elementet er spyet i Studio.

1. **Notat om e-postfeil.** Jeg vet ikke hvilken action i `Work Queues` som kan registrere dette i 7.4, og har ikke funnet på en. Utvikler avklarer (steg 12). Dette dekkes ikke av testene.
2. **Teksten «CRM-oppdatering feilet:»** vises også for uventede feil på hovedsiden. Det følger bestillingen, men kan villede.
3. **`CRM - Kunde`** finnes ikke i repoet. Antakelsen om at objektet kaster unntak ved alle feil er et mock-svar og må bekreftes.
4. **Svarene i bestillingen er mock-svar**, ikke fra Kundeservice.
5. **Linjeskift i e-posttekst** (`Chr(13) & Chr(10)`) må verifiseres i Studio.

## Forslag til commit

```
CR-0043 (demo): feilhåndtering og e-posttekst i adresseendring, AI-generert XML

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```
