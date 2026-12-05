---
description: Kjør et endringsønske (CR) gjennom hele flyten i AGENTS.md
argument-hint: CR-nummer, f.eks. CR-0042
---
Behandle endringsønsket $ARGUMENTS etter arbeidsflyten i AGENTS.md:

1. Finn `changes/$ARGUMENTS-*/bestilling.md` og les den.
2. Opprett eller bytt til grenen `cr/$ARGUMENTS`.
3. Skriv `analyse.md` med konsekvensanalyse og spec-sjekk. Finner du uklarheter som endrer løsningen, still spørsmålene og stopp.
4. Skriv eller oppdater testcaser i `tests/`, gjør klasse A-endringer i `src/`, og skriv `studio-instruks.md` for klasse B.
5. Kjør `python tools/bptools.py all` og `python tools/bptools.py test`, og rett eventuelle valideringsfeil.
6. Skriv `endringslogg.md` og foreslå en commit-melding. Ikke push og ikke lag PR uten at jeg ber om det.
