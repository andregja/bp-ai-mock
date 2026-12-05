---
mode: agent
description: Kjør et endringsønske (CR) gjennom hele flyten i AGENTS.md
---
Behandle endringsønsket ${input:cr:CR-nummer, f.eks. CR-0042} etter arbeidsflyten i AGENTS.md:
les bestillingen, skriv konsekvensanalyse og spec-sjekk (stopp ved uklarheter), skriv tester, gjør klasse A-endringer
i `src/`, skriv Studio-instruks for klasse B, kjør `python tools/bptools.py all` og `python tools/bptools.py test`,
og skriv `endringslogg.md`.
