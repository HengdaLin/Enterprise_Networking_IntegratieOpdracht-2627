# 0005 – Traefik met file provider, zonder Docker-socket

**Datum:** besluit en uitvoering 06-12-2026, genoteerd 08-12-2026
**Status:** aanvaard

## Context

Traefik op `edge01` is het enige normale toegangspunt voor de webdiensten (opdracht §6.5). Het moet routes naar backends op `media01` en `game01` kennen. Traefik kan zijn routes uit Docker-labels halen (Docker provider, vereist toegang tot de Docker-socket) of uit een bestand (file provider).

## Besluit

- File provider: routes en middlewares staan in `edge01/traefik/dynamic/routes.yml`; de statische configuratie (entrypoints, provider, logging) staat apart in `edge01/compose.yml`.
- Geen Docker-socket in de Traefik-container, dashboard en API uit (`api.dashboard=false`, `api.insecure=false`).
- Image vastgepind op digest (Traefik 3.8.0), container `read_only`, `cap_drop: ALL` met enkel `NET_BIND_SERVICE`, `no-new-privileges`, CPU- en geheugenlimiet.
- Entrypoint `web` (poort 80) enkel op het labadres en het Tailscale-adres van `edge01`, niet op `0.0.0.0`.
- `aliasHeadersStrategy=delete`, zodat nagemaakte identity-headers niet doorgegeven worden.

## Waarom

- De backends staan op andere VM's (`media01`, `game01`); Docker-labels op `edge01` zouden daar toch niets automatisch ontdekken.
- Toegang tot de Docker-socket komt neer op root op de host. Een proxy die van buiten bereikbaar is, mag dat niet hebben (zie ook risico R04).
- Een routebestand is te lezen, te diffen in Git en te controleren met `curl` vóór en na een wijziging (zo bewezen bij de security headers, commit `cfbe786`).

## Alternatieven

- Docker provider met labels: handiger bij veel containers op één host, maar vraagt de socket en past niet bij backends op andere VM's.
- Dashboard aanzetten voor troubleshooting: niet nodig; troubleshooting loopt via de accesslog op stdout (`docker logs`).

## Gevolgen en risico's

- Een routefout is een bestandsfout: wijzigingen vragen een bewuste bewerking en controle. Het bestand moet LF-regeleinden hebben (CRLF gaf een mislukte `sed`-aanpassing; zie procesdossier).
- Geen automatische ontdekking van nieuwe routes (bewust).
- Bewijs: `PRX-01`, `PRX-03` (dashboardpoort niet bereikbaar), `docs/access/reverse-proxy.md`.
- ⏳ `maxResponseBodySize` voor forward auth en de instelling van Jellyfin voor een gekende proxy zijn niet apart getest.
