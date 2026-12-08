# 0008 – Jellyfin via OIDC-plugin, autorisatie in Authentik

**Datum:** besluit en uitvoering 07-12-2026, genoteerd 08-12-2026
**Status:** aanvaard

## Context

Jellyfin heeft geen ingebouwde OIDC. De opdracht vraagt een login via Authentik met de authorization code flow en toegang enkel voor de bedoelde groep (§6.8). Het originele plugin-project (`9p4/jellyfin-plugin-sso`) is op 12-05-2026 gearchiveerd; de enige bruikbare kandidaat voor Jellyfin 12.4 is de fork van K0lin (versie 5.1.1). De README noemt het alpha, enkel voor de webinterface en Quick Connect, zonder logout-callback.

## Besluit

- Plugin van K0lin 5.1.1, versie vastgepind. Configuratie (client-ID, secret) staat niet in Git.
- Authentik-provider: OAuth2/OIDC, *Confidential*, grant types enkel *Authorization Code* en *Refresh token*, strikte redirect-URI, scopes `openid profile email`.
- **Autorisatie in Authentik**: de applicatie `Jellyfin` heeft één binding op `pp-media-users`. De plugin beslist zelf niet over toegang.
- Jellyfin staat niet achter forward auth in Traefik: de plugin doet de OIDC-flow zelf.
- `extra_hosts` in `media01/jellyfin/compose.yml` zodat de container `auth.pixelpeak.test` bereikt via `edge01` (F25).
- Lokale beheerder `hengda` blijft als noodtoegang.

## Waarom

- Een alpha-fork van een derde partij is het minst betrouwbare onderdeel; daarom ligt de toegangsbeslissing niet daar, maar in Authentik.
- Forward auth vóór Jellyfin zou naast de plugin een tweede, concurrerende beslissing zijn (eigen afweging; niet getest ⏳).
- Containers lossen `.test`-namen niet op via de Docker-resolver, dus een vaste `extra_hosts`-regel naar `edge01` is nodig.

## Alternatieven

- Forward auth voor Jellyfin zonder plugin: Jellyfin zou daarna nog steeds een eigen account of login nodig hebben.
- Enkel lokale Jellyfin-accounts: geen centrale lifecycle en geen MFA.
- Een andere plugin: geen onderhouden alternatief gevonden voor Jellyfin 12.4.

## Gevolgen en risico's

- Bugs of kwetsbaarheden zonder upstream-herstel (R19). Terugval: plugin verwijderen en de lokale beheerder gebruiken.
- OIDC-verkeer loopt over HTTP (R20, besluit `0007`).
- De lokale Jellyfin-login blijft naast SSO bestaan en omzeilt Authentik en MFA (R21 ⏳).
- Het IP in `extra_hosts` is vast: valt `edge01` weg, dan faalt de OIDC-flow.
- Fouten tijdens de inrichting: `invalid_client` (providerinstellingen niet opgeslagen) en `Forbidden` op de userinfo-aanvraag (lege scope). De Jellyfin-SSO-fout van 07-12 staat in `docs/operations/incident-report.md`.
- Bewijs: `JEL-01`, `JEL-02`, `VPN-01`, `VPN-04`, `FAIL-01`.
