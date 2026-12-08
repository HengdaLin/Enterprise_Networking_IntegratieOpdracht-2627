# 0007 – HTTP zonder TLS in het lab

**Datum:** besluit 06-12-2026 (Traefik), bevestigd 07-12-2026 (OIDC), genoteerd 08-12-2026
**Status:** aanvaard voor het lab, **niet** voor productie

## Context

De diensten draaien op namen onder `pixelpeak.test` (gereserveerd, niet publiek). Traefik luistert enkel op poort 80. Voor TLS zou een certificaat voor die namen nodig zijn, wat in dit lab een eigen certificaatautoriteit betekent.

## Besluit

- Alleen HTTP op het lab- en het Tailscale-adres van `edge01`.
- Geen HSTS, want HSTS betekent niets zonder TLS (`docs/access/reverse-proxy.md` §5.1).
- Jellyfin-SSO-plugin met *Disable OpenID HTTPS discovery* aan, omdat de OIDC-discovery over HTTP loopt.
- Het verkeer tussen `edge01` en de backends loopt binnen het labnetwerk.

## Waarom

- Een interne CA bouwen en op alle testtoestellen vertrouwen is extra werk dat de toegangsbeslissingen (de kern van de opdracht) niet verandert.
- Over Tailscale is het pad tussen de nodes al versleuteld (WireGuard); over het labnetwerk niet. Dat onderscheid is mijn eigen inschatting en niet apart getest ⏳.

## Alternatieven

- Interne CA met certificaten voor `*.pixelpeak.test` op Traefik: de juiste productie-oplossing, hier niet uitgevoerd ⏳.
- Zelfondertekende certificaten per dienst: veel waarschuwingen en hetzelfde vertrouwensprobleem.

## Gevolgen en risico's

- Wachtwoorden, sessiecookies, OIDC-codes en tokens gaan onversleuteld over het labnetwerk (R03, R20).
- Cookies kunnen niet als `Secure` worden gemarkeerd ⏳ (niet gecontroleerd).
- Dit is een bewuste aanvaarding binnen een geïsoleerd lab met zwakke labwachtwoorden; in productie is TLS verplicht.
- Verwijzing: `docs/testing/risk-register.md` R03 en R20.
