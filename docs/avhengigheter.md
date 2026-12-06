<!-- GENERERT – ikke rediger -->
# Avhengighetskart

Hvem bruker hva. Brukes til konsekvensanalyse før endringer.

## Object-actions

| Objekt → action | Brukt av (prosess / side / stage) |
|---|---|
| CRM - Kunde → Oppdater adresse | Kunde - Adresseendring / Oppdater adresse / «Oppdater i CRM» |
| Outlook - E-post → Send e-post | Faktura - Godkjenning / Behandle faktura / «Send til manuell godkjenning» |
| Outlook - E-post → Send e-post med tekst | Kunde - Adresseendring / Send e-post til kunde / «Send bekreftelse» |
| SAP - Faktura → Godkjenn faktura | Faktura - Godkjenning / Behandle faktura / «Godkjenn i SAP» |
| SAP - Leverandør → Hent status | Faktura - Godkjenning / Behandle faktura / «Hent leverandørstatus» |
| Work Queues → Get Next Item | Faktura - Godkjenning / Main Page / «Hent neste sak»<br>Kunde - Adresseendring / Main Page / «Hent neste sak» |
| Work Queues → Mark Completed | Faktura - Godkjenning / Main Page / «Merk fullført»<br>Kunde - Adresseendring / Main Page / «Merk fullført» |
| Work Queues → Mark Exception | Faktura - Godkjenning / Main Page / «Merk unntak»<br>Kunde - Adresseendring / Main Page / «Merk unntak» |

## Miljøvariabler

| Miljøvariabel | Brukt av |
|---|---|
| Godkjenner e-post | Faktura - Godkjenning |
