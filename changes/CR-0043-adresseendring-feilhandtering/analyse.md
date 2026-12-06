# CR-0043 – Konsekvensanalyse og spec-sjekk

_Skrevet av AI-agent 2026-12-06, gjennomgått av: ______
Status: **svar mottatt 2026-12-06 (mock-svar i bestilling.md). Tester skrevet, Studio-instruks skrevet.**_

## 1. Berørte elementer

| Prosess / objekt | Side | Stage | Hva |
|---|---|---|---|
| Kunde - Adresseendring | Main Page | (ny) Recover / Resume / «Merk unntak» | Ny feilhåndtering etter mønsteret i *Faktura - Godkjenning* («Feil i sak» → «Fortsett» → «Merk unntak», `Mark Exception` med `Exception Reason`) |
| Kunde - Adresseendring | Oppdater adresse | «Oppdater i CRM» (Action) | Ingen endring i selve kallet. Action har **ingen outputs**, så feil kan bare oppdages som unntak |
| Kunde - Adresseendring | Oppdater adresse | «Send bekreftelse» (Action) | Må få tekst med ny adresse, og må hoppes over uten e-postadresse |
| Kunde - Adresseendring | Oppdater adresse | (ny) Decision «Har kunden e-post?» | Ny gren før «Send bekreftelse» |
| Outlook - E-post | Send e-post | Input `Til`, `Emne` | Har **ingen** input for tekst. Ny input krever nytt element i applikasjonsmodellen (`Tekst felt`), ny Write-stage og ny input-stage |

**Andre roboter som deler objekt:** `Outlook - E-post → Send e-post` brukes også av
*Faktura - Godkjenning* («Behandle faktura» / «Send til manuell godkjenning»), kilde `docs/avhengigheter.md`.
Bestillingen sier at fakturaroboten ikke skal endres. Å legge en input på den eksisterende actionen
kan likevel treffe den (se spørsmål 5). `CRM - Kunde` finnes ikke i `src/` (validator W102), så vi kan ikke se hva den gjør ved feil.

## 2. Spec-sjekk: uklarheter som endrer løsningen

| # | Funn | Hvorfor det betyr noe |
|---|---|---|
| 1 | **Hva hvis CRM går bra, men e-posten feiler?** Bestillingen dekker bare CRM-feil. | Med én Recover på Main Page havner begge feil i «unntak». Saken kan da bli rekjørt, og CRM oppdateres to ganger. Alternativet er egen håndtering av e-postfeil, så saken er *fullført* med en merknad. Dette bestemmer flytens form. |
| 2 | **Hva regnes som «uten e-postadresse»?** Tom tekst, bare mellomrom, eller ugyldig format? | Bestemmer uttrykket i ny Decision. Bare «tom» er enkelt. Format-sjekk er mer logikk å teste og vedlikeholde. |
| 3 | **Hva skal e-posten si?** «Kort tekst med den nye adressen» er ingen ordlyd. | Teksten er forretningsinnhold og skal godkjennes av Kundeservice. Trenger også hilsen, signatur og språk. |
| 4 | **Hva er en «tydelig årsak» i køen?** I faktura-prosessen brukes `ExceptionDetail()`, som er teknisk tekst. | Kundeservice leser den i køoversikten. Vil de ha for eksempel «CRM-oppdatering feilet: …», eller holder teknisk tekst? |
| 5 | **Skal fakturaroboten kunne bli påvirket?** Ny påkrevd input på `Send e-post` gjør at *Faktura* kaller en action med manglende input. | To veier: (a) ny action `Send e-post med tekst` ved siden av den gamle, som rører ikke fakturaroboten (anbefalt); (b) endre `Send e-post` og oppdatere begge prosesser, som bryter «fakturaroboten skal ikke endres». |
| 6 | **Hva betyr «feiler» for CRM?** `Oppdater adresse` har ingen output, så en logisk feil (for eksempel ukjent kundenr) vises bare hvis objektet kaster unntak. | Uten kjennskap til `CRM - Kunde` vet vi ikke om alle feil fanges. Må avklares med utvikler. |
| 7 | Ønsket driftsdato 15.2.2027. | Release må planlegges i Release Manager. Ingen datologikk i roboten. |

### Svar og konsekvens for løsningen

| # | Svar (mock) | Konsekvens |
|---|---|---|
| 1 | E-postfeil gir **fullført**, ikke unntak | E-postsending flyttes til egen side med egen Recover. Recover gjelder hele siden i BP, så CRM-feil og e-postfeil kan bare skilles ved å ha dem på hver sin side |
| 2 | Tom eller bare mellomrom | `Trim([Saksdata.E-post]) <> ""` |
| 3 | Fast ordlyd, bokmål | Tekst bygges i en Calculation på den nye siden |
| 4 | «CRM-oppdatering feilet: » + teknisk melding | Uttrykk på `Exception Reason` i «Merk unntak» |
| 5 | Ny action `Send e-post med tekst` | Eksisterende `Send e-post` og fakturaroboten er uendret |
| 6 | CRM kaster unntak ved alle feil | Ingen ny output. Utvikler må bekrefte i `CRM - Kunde` (finnes ikke i repo, W102) |
| 7 | 15.2.2027 | Release Manager |

**Nye åpne punkter etter svarene**

- Svar 1 sier at e-postfeilen skal noteres på saken. Jeg vet ikke hvilken action i `Work Queues` som gjør det i 7.4 (for eksempel tag eller notat). Jeg har ikke funnet på en. Utvikler må sjekke i Studio, se `studio-instruks.md` steg 12.
- Recover på hovedsiden fanger også uventede feil, for eksempel manglende saksdata. De får da også begrunnelsen «CRM-oppdatering feilet: …». Det er det svar 4 ber om, men teksten kan villede.

## 3. Endringsklasse

| Del | Klasse | Utføres av |
|---|---|---|
| Recover / Resume / Merk unntak på Main Page | **B** | Utvikler i Studio |
| Decision «Har kunden e-post?» | **B** | Utvikler i Studio |
| Ny action eller ny input for e-posttekst (objekt) | **B** | Utvikler i Studio |
| Input `Tekst` på «Send bekreftelse» | **B** | Utvikler i Studio (følger ny signatur) |
| Ordlyd i e-posttekst | **A** (tekst/uttrykk), men først når punkt 3 er avklart | AI i `src/` |

Nesten alt er klasse B. Det er lite AI-en kan gjøre direkte i XML i denne CR-en.

## 4. Risiko

- **Middels:** ny feilhåndtering endrer hva som skjer med hengende saker. Spesielt rekjøring etter e-postfeil (spørsmål 1).
- **Middels:** delt objekt med fakturaroboten (spørsmål 5).
- **Lav:** selve tekstendringen.
- Valideringen gir i dag W102 for `CRM - Kunde`. Det er ikke ny, men gjør at vi ikke kan verifisere CRM-siden i repoet.
