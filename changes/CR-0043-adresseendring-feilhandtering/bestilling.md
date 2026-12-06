# CR-0043 – Feilhåndtering og bedre bekreftelse ved adresseendring

**Fra:** Kundeservice (teamleder, kundedata)
**Ønsket i drift:** 15. februar 2027

Hei,

Vi har hatt noen saker i det siste der kunden har meldt adresseendring, men der den gamle adressen står igjen i CRM.
Når vi ser i køen «Kunde Adresseendring» står saken bare der som «under arbeid», og ingen av oss får vite at noe gikk galt.
Det er først når kunden ringer at vi oppdager det.

Vi ønsker derfor:

1. Hvis oppdateringen i CRM feiler, skal saken **merkes som unntak** i køen, med en tydelig årsak, slik at vi ser den i oversikten vår.
   Roboten skal så gå videre til neste sak og ikke stoppe.
2. Kunden skal **ikke** få bekreftelse hvis CRM-oppdateringen har feilet.
3. E-posten til kunden har i dag bare emnet «Adressen din er oppdatert» og ingen tekst. Den skal ha en kort tekst
   med den nye adressen, slik at kunden kan se at det er riktig.
4. Saker uten e-postadresse skal fortsatt oppdateres i CRM, men det skal ikke sendes e-post.

Dette gjelder bare adresseendring. Fakturaroboten skal ikke endres.

Mvh
Kundeservice

---
### Svar på spørsmål fra analysen (lagt inn 2026-12-06) — MOCK-SVAR
1. **CRM OK, men e-post feiler:** saken skal være **fullført**, ikke unntak, siden adressen er oppdatert. Merk e-postfeilen i saksnotatet slik at Kundeservice kan sende bekreftelsen manuelt. Saken skal **ikke** rekjøres (unngå dobbel CRM-oppdatering).
2. **«Uten e-postadresse»:** tom tekst eller bare mellomrom. Vi trenger ikke formatsjekk.
3. **Ordlyd i e-posten:**
   > Hei,
   >
   > Vi har oppdatert adressen din. Ny adresse er:
   > {Ny adresse}
   >
   > Stemmer ikke dette, ta kontakt med oss.
   >
   > Hilsen Kundeservice
   Norsk bokmål. Ingen språkvalg per kunde.
4. **Årsak i køen:** lesbar tekst på formen «CRM-oppdatering feilet: » etterfulgt av den tekniske meldingen.
5. **Delt objekt:** lag en **ny action** `Send e-post med tekst` i `Outlook - E-post`. Den eksisterende `Send e-post` skal være uendret, slik at fakturaroboten ikke berøres.
6. **Hva «feiler» betyr for CRM:** utvikler bekrefter at `CRM - Kunde → Oppdater adresse` kaster unntak ved alle feil, inkludert ukjent kundenummer. Ingen ny output trengs.
7. **Driftsdato:** 15.2.2027 står fast. Release planlegges i Release Manager.
