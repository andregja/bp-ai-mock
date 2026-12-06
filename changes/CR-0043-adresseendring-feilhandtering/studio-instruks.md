# CR-0043 – Instruks til utvikler i Blue Prism Studio (klasse B)

**Objekt:** Outlook - E-post (ny action)
**Prosess:** Kunde - Adresseendring (hovedside og side «Oppdater adresse», ny side «Send e-post til kunde»)
**Ikke rør:** `Send e-post` i Outlook - E-post, og Faktura - Godkjenning. Fakturaroboten bruker den eksisterende actionen.

> **Demo-status (2026-12-06):** AI-en har gjort steg 1, 2, 4–11 direkte i XML på grenen `cr/CR-0043`, som en test
> av hvor langt det går uten Studio. XML-formatet er ikke verifisert mot ekte 7.4. **Bruk stegene under som sjekkliste
> når du åpner prosessen i Studio.** Det som faktisk gjenstår:
>
> - **Steg 3 og 4:** spy «Tekst felt» og legg inn «Write Tekst felt». Merket med en Note-stage «STUDIO: Write Tekst felt»
>   i objektet. Til dette er gjort sender actionen e-post **uten** tekst (validator W103 på «Tekst»).
> - **Steg 8 og 12:** velg action i `Work Queues` for notat om e-postfeil. Merket med Note-stage «STUDIO: noter e-postfeil på saken».
> - **Steg 7:** verifiser linjeskift `Chr(13) & Chr(10)`.
> - Sjekk plassering på lerretet, at alt importeres, og fjern Note-stagene når de er løst.

Bruk samme mønster som i *Faktura - Godkjenning* der det finnes (Recover → Resume → Merk unntak).

## Del 1 – Outlook - E-post: ny action «Send e-post med tekst»

1. Åpne objektet i Studio på DEV. Dupliser siden **Send e-post** og gi kopien navnet **Send e-post med tekst**. Publiser den som action.
2. På den nye siden: legg til et dataelement **Tekst** (text), og legg det til som input på Start-stage, sammen med **Til** og **Emne**.
3. Åpne Application Modeller. Spy e-postens tekstfelt og lag et nytt element **Tekst felt**, på samme måte som «Emne felt». Ikke gjenbruk et eksisterende element.
4. Legg til en **Write**-stage **Write Tekst felt** (`[Tekst]` til «Tekst felt») etter «Write Emne felt» og før «Navigate Send knapp».
5. Koble om slik at flyten blir: Start → Write Til felt → Write Emne felt → Write Tekst felt → Navigate Send knapp → Slutt.

## Del 2 – Kunde - Adresseendring

### Ny side «Send e-post til kunde»

6. Opprett siden. Legg til dataelementet **E-posttekst** (text).
7. Flyt: **Start** → Calculation **Lag e-posttekst** → Action **Send bekreftelse** → **Slutt**.
   - «Lag e-posttekst» skriver til `[E-posttekst]`. Uttrykk (linjeskift med `Chr(13) & Chr(10)`, verifiser i Studio):
     `"Hei," & Chr(13) & Chr(10) & Chr(13) & Chr(10) & "Vi har oppdatert adressen din. Ny adresse er:" & Chr(13) & Chr(10) & [Saksdata.Ny adresse] & Chr(13) & Chr(10) & Chr(13) & Chr(10) & "Stemmer ikke dette, ta kontakt med oss." & Chr(13) & Chr(10) & Chr(13) & Chr(10) & "Hilsen Kundeservice"`
   - «Send bekreftelse» kaller `Outlook - E-post` → **Send e-post med tekst**: `Til = [Saksdata.E-post]`, `Emne = "Adressen din er oppdatert"`, `Tekst = [E-posttekst]`.
8. Legg til **Recover** `Feil ved e-post` → **Resume** `Fortsett` → Calculation/Action **Noter e-postfeil** → **Slutt** på denne siden. Siden har sin egen Recover, så e-postfeil fanges her og stopper ikke saken. Se steg 12 for «Noter e-postfeil».

### Side «Oppdater adresse»

9. Fjern stagen **Send bekreftelse** (Action) fra denne siden. Behold **Oppdater i CRM**, og la siden **ikke** ha Recover, slik at CRM-feil sendes videre til hovedsiden.
10. Legg til en **Decision** `Har kunden e-post?` etter «Oppdater i CRM»:
    - Uttrykk: `Trim([Saksdata.E-post]) <> ""`
    - **Ja** → ny **SubSheet** `Send e-post til kunde` → Slutt
    - **Nei** → Slutt

### Hovedside

11. Legg til **Recover** `Feil i sak` → **Resume** `Fortsett` → Action **Merk unntak** → «Hent neste sak» (som i faktura-prosessen):
    - `Work Queues` → **Mark Exception**
    - `Item ID = [Sak ID]`
    - `Exception Reason = "CRM-oppdatering feilet: " & ExceptionDetail()`

### Notat om e-postfeil

12. «Noter e-postfeil» (steg 8) skal registrere på saken at bekreftelsen ikke ble sendt, så Kundeservice kan sende den manuelt. **Sjekk i Studio hvilken action i `Work Queues` som kan bære et notat eller en tag i 7.4.** Bruk bare en action som finnes. Hvis ingen passer, avklar med Kundeservice (for eksempel eget dataelement og logg). Ikke endre `Mark Completed`.

## Til slutt

13. Lagre, eksporter, og kjør `python tools/bptools.py all` og `python tools/bptools.py test` på grenen.
    **TC01–TC05 for Kunde - Adresseendring skal da bli grønne.**
14. Test i BP DEV (se endringsloggen). Commit med meldingen `CR-0043: feilhåndtering og e-posttekst i adresseendring`.

Forventet flyt etterpå:

```mermaid
flowchart TD
  H["Hent neste sak"] --> F{"Sak funnet?"}
  F -->|Nei| E(["Slutt"])
  F -->|Ja| O[["Oppdater adresse"]]
  O --> M["Merk fullført"] --> H
  R[/"Feil i sak (Recover)"/] --> U["Merk unntak<br/>CRM-oppdatering feilet: …"] --> H
```

Side «Oppdater adresse»:

```mermaid
flowchart TD
  C["Oppdater i CRM"] --> D{"Har kunden e-post?"}
  D -->|Ja| S[["Send e-post til kunde"]] --> Z(["Slutt"])
  D -->|Nei| Z
```
