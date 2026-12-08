# Reverse proxy (Traefik op `edge01`)

**Laatst bijgewerkt:** 08-12-2026
**Status:** beschreven op basis van de draaiende configuratie (`edge01/compose.yml` en `edge01/traefik/dynamic/routes.yml`, gelezen en aangevuld met de headers-middleware op 08-12-2026) en de uitgevoerde acceptatietests. Wat niet bewezen is, staat als ⏳.

Traefik is het enige normale toegangspunt voor de webdiensten. Authenticatie en autorisatie gebeuren niet in Traefik zelf, maar in Authentik: via forward auth voor de adminapp en de wereldkaart, en via OIDC voor Jellyfin. Verwante documenten: `docs/access/identity-access-matrix.md` (wie mag wat), `docs/network/zones-access-matrix.md` (poorten en zones) en `docs/access/tailscale-policy.md`.

## 1. Ontwerp in het kort

| Onderdeel | Keuze |
| --- | --- |
| Image | `traefik` 3.8.0, vastgepind op digest |
| Providers | enkel de bestandsprovider (`--providers.file.directory`, met `watch`); geen Docker-socket in de container |
| Static config | opties in `command:` van `edge01/compose.yml` |
| Dynamic config | `edge01/traefik/dynamic/routes.yml`, als alleen-lezen volume gemount |
| Entrypoint | `web` op poort 80 (HTTP, geen TLS: zie §8) |
| Publicatie | poort 80 gepubliceerd op het labadres (`10.20.27.181`) en het Tailscale-adres (`100.99.30.35`) van `edge01`, via `EDGE_LAN_IP` en `EDGE_TS_IP` uit `.env`; niet op `0.0.0.0` |
| Dashboard en API | uit: `--api.dashboard=false`, `--api.insecure=false` |
| Header-aliassen | `--entrypoints.web.http.aliasHeadersStrategy=delete`: headers die een andere headernaam nabootsen (bv. `X_Auth_User`) worden verwijderd |
| Security headers | middleware `secure-headers` (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`, `Permissions-Policy` zonder camera, microfoon en locatie) op `join`, `admin` en `map`; zie §5.1 |
| Containerbeperking | `read_only`, `cap_drop: ALL` met enkel `NET_BIND_SERVICE`, `no-new-privileges`, `cpus: "0.5"`, `mem_limit: 128m` |
| Telemetrie | `checknewversion` en `sendanonymoususage` uit |

Static en dynamic config zijn gescheiden: de entrypoints en providers staan in `compose.yml` (wijzigen vraagt een herstart van de container), de routes, middleware en services staan in `routes.yml` (wordt live herladen).

## 2. Wat "publiek" betekent in dit lab

Er wordt niets op het internet gepubliceerd. De publieke buitenzijde bestaat uit twee paden:

| Pad | Adres | Bron die ik gebruikt heb |
| --- | --- | --- |
| lokaal labpad | `10.20.27.181:80` | het beheerwerkstation (`10.21.2.100`, via de VPN van school) en de drie VM's |
| Tailscale-pad | `100.99.30.35:80` | testtoestel buiten het lab met een gewone tailnetgebruiker, en het werkstation |

Beide entrypoints bieden dezelfde routes aan (`PRX-01` labpad, `WEB-01`, `VPN-01` en `VPN-04` Tailscale-pad). Het verschil tussen een publieke route en een publiek bereikbare backend: de route `join.pixelpeak.test` is zonder login bereikbaar, maar de backend `media01:8081` is alleen bereikbaar vanaf `edge01` (zie §6).

## 3. Routes

| Hostname | Router | Middleware | Service (backend) | Beveiliging | Bewijs |
| --- | --- | --- | --- | --- | --- |
| `jellyfin.pixelpeak.test` | `jellyfin` | geen | `10.20.27.182:8096` (`media01`) | geen forward auth; toegang tot de inhoud via Authentik OIDC (SSO-plugin) | `PRX-01`, `JEL-01`, `JEL-02`, `VPN-01` |
| `auth.pixelpeak.test` | `authentik` | geen | `10.20.27.182:9000` (`media01`) | login- en enrollmentflows zijn publiek bereikbaar; beheer enkel voor `pp-it-admins` (⏳ beheerrol niet apart getest) | `PRX-01`, `IAM-03`, `IAM-04` |
| `admin.pixelpeak.test` | `admin` | `secure-headers`, `authentik-fwd` | `10.20.27.182:8080` (`media01`) | forward auth, groep `pp-it-admins`, TOTP | `IAM-01`, `IAM-02` |
| `admin.pixelpeak.test` + `/outpost.goauthentik.io/` | `admin-outpost` (priority 100) | geen | `10.20.27.182:9000` | outpostpad van Authentik | `IAM-01` |
| `join.pixelpeak.test` | `join` | `secure-headers` | `10.20.27.182:8081` (`media01`) | zonder login (bewust) | `WEB-01`, `WEB-02` |
| `map.pixelpeak.test` | `map` | `secure-headers`, `authentik-fwd` | `10.20.27.183:8082` (`game01`) | forward auth, groep `pp-map-viewers` | `MAP-01`, `MAP-02`, `MAP-03` |
| `map.pixelpeak.test` + `/outpost.goauthentik.io/` | `map-outpost` (priority 100) | geen | `10.20.27.182:9000` | outpostpad van Authentik | `MAP-01` |

De middleware `secure-headers` staat bij `admin` en `map` vóór `authentik-fwd`, zodat ook de doorverwijzing naar de login (`302`) de headers meekrijgt. Alle routers gebruiken enkel het entrypoint `web`. Een onbekende hostnaam geeft `404` (`PRX-01`, `nietbestaand.pixelpeak.test`).

In `routes.yml` staat ook een service `whoami`, waarnaar geen enkele router verwijst. De bijbehorende container `pp-whoami` (zonder gepubliceerde poort) is een overblijfsel van de eerste forward-authtests en wordt niet gebruikt ⏳ (opruimen mogelijk).

## 4. Forward auth en het outpostpad

De middleware `authentik-fwd` stuurt bij elke aanvraag een subrequest naar de embedded outpost van Authentik:

```text
address: http://10.20.27.182:9000/outpost.goauthentik.io/auth/traefik
trustForwardHeader: true
authResponseHeaders: X-authentik-username, X-authentik-groups, X-authentik-email,
                     X-authentik-name, X-authentik-uid
```

- **Beslissing per aanvraag.** Zonder geldige sessie antwoordt de outpost met een doorverwijzing naar `auth.pixelpeak.test` (`302`); Traefik geeft dan geen backendinhoud door (`PRX-01`, `IAM-02`).
- **Outpostpad met voorrang.** Voor `admin` en `map` bestaat een tweede router op het pad `/outpost.goauthentik.io/` met `priority: 100`. Die gaat rechtstreeks naar Authentik en heeft geen forward auth, zodat de terugkeer na het inloggen (callback) niet zelf weer door de forward auth gaat. De hoofdrouter heeft de standaardprioriteit (de lengte van de regel) en blijft daaronder.
- **Headers.** Alleen de vijf `authResponseHeaders` worden uit het antwoord van de outpost naar de backend doorgegeven. Een zelf aangeleverde `X-authentik-*`-header geeft geen toegang (`IAM-02`, `MAP-03`: `302` met en zonder gespoofde headers).
- **Fail closed.** Als de outpost niet bereikbaar is, geeft Traefik een foutcode in plaats van inhoud (`500` na circa 30 s). De publieke uitnodigingspagina blijft `200` (`FAIL-01`). De time-out van circa 30 s is veilig maar traag ⏳ (een kortere time-out is een mogelijke verbetering).
- **Jellyfin zonder forward auth.** De route heeft bewust geen middleware: Jellyfin gebruikt zijn eigen OIDC-login via Authentik. De loginpagina zelf is daardoor bereikbaar zonder Authentik; de inhoud niet (`VPN-01`, afbakening).

## 5. Statische instellingen die er toe doen

- `aliasHeadersStrategy=delete` voorkomt dat een client een header laat doorgaan onder een andere schrijfwijze (`_` in plaats van `-`).
- Er is geen Docker-provider: een container kan zich niet zelf als route aanmelden en Traefik heeft geen toegang tot de Docker-socket.
- `providers.file.watch=true`: een wijziging in `routes.yml` wordt zonder herstart opgepikt.

### 5.1 Security headers

De headers worden centraal in Traefik gezet (`secure-headers`) op de routes waarvan de backend zelf geen headers meestuurt: de uitnodigingspagina, de adminapp en de wereldkaart. Gemeten op 08-12-2026 met `curl.exe -I` via het labpad (`PRX-01`, aanvulling): alle vier de headers aanwezig bij `join` (`200`), `admin` en `map` (`302`).

- Jellyfin en Authentik zijn bewust niet aangepast, om de webclient en de loginflows niet te breken. Authentik stuurt zelf `X-Content-Type-Options`, `X-Frame-Options` en `Referrer-Policy` mee (zelfde meting). ⏳ Of de Traefik-headers ook op Jellyfin zouden werken, is niet getest.
- Er is geen `Content-Security-Policy` ingesteld ⏳ en geen `Strict-Transport-Security`, omdat er geen TLS is (zie §8).

## 6. Backendisolatie

Traefik bereikt de backends op `media01` en `game01`; eindgebruikers niet rechtstreeks. Dat is afgedwongen met `forward`-regels in nftables op `media01` en `game01`, telkens enkel met bron `10.20.27.181` (`edge01`):

| Backend | VM | Poort |
| --- | --- | --- |
| Adminapp | `media01` | 8080 |
| Uitnodigingspagina | `media01` | 8081 |
| Jellyfin | `media01` | 8096 |
| Authentik | `media01` | 9000 |
| Wereldkaart | `game01` | 8082 |
| PostgreSQL | `media01` | geen gepubliceerde poort |

Bewijs: `PRX-02`, `PRX-03`, `WEB-02`, `MAP-03`, `IAM-02`. Vanaf het werkstation en vanaf de andere VM's zijn deze poorten niet bereikbaar, vanaf `edge01` wel. Het Traefik-dashboard bestaat niet (`/dashboard/` en `/api/rawdata` geven `404`, `PRX-03`).

Uitzondering die ik bewust zo laat staan: `forwardAuth.address` wijst rechtstreeks naar `10.20.27.182:9000` en loopt dus niet via een eigen route. Poort 9000 is net zoals de andere backends enkel voor `edge01` open.

## 7. Logging en foutonderzoek

- Accesslogging staat aan (`--accesslog=true`, naar de container-stdout; logniveau `INFO`).
- Methodisch onderzoek van een foute route of backend:
  1. `docker logs pp-traefik --tail 50` op `edge01`: de accesslog toont per aanvraag router, service en statuscode; `404` betekent geen router gevonden, `502` of `504` een backend die niet antwoordt, `500` een mislukte forward auth.
  2. `curl` met `--resolve` naar `10.20.27.181` of `100.99.30.35` om DNS uit te sluiten.
  3. Vanaf `edge01` rechtstreeks `curl` naar de backendpoort; lukt dat niet, dan ligt het aan de backend of aan de `forward`-regels (`sudo nft list chain inet pixelpeak forward` op de backend-VM en `journalctl -k` voor de weigerlogs).
- De accesslog bewaart de volledige aanvraagregel, dus ook de querystring. Op 08-12-2026 bevatte hij 27 regels met `code=`: 18 voor de Jellyfin-OIDC-callback (`/sso/OID/redirect/pixelpeak`) en 9 voor de callback van de Authentik-outpost (`/outpost.goauthentik.io/callback`). Een autorisatiecode is eenmalig en kortlevend en de log is enkel leesbaar voor de beheerder met Docker-toegang op `edge01`, maar de waarden staan wel in de log. Opgenomen als `R22`. ⏳ De querystring niet loggen of de logbewaring beperken is niet getest.

## 8. Bekende beperkingen en open punten

| Punt | Status |
| --- | --- |
| Geen TLS: enkel HTTP op poort 80 (risico R03, R20). Aanvaard in het lab met `.test`-domeinen; in productie een interne CA | aanvaard in lab |
| Security headers zijn centraal ingesteld op `join`, `admin` en `map` (§5.1); niet op Jellyfin en Authentik; geen `Content-Security-Policy` | gedeeltelijk, CSP ⏳ |
| Traefik waarschuwt bij het laden dat `maxResponseBodySize` bij de forward-authmiddleware niet is ingesteld (mogelijk geheugenmisbruik door een onbegrensd antwoord) | ⏳ een limiet instellen is een mogelijke verbetering |
| Traefik staat in Jellyfin als gekende proxy ingesteld (de opdracht vraagt dit) | ⏳ niet vastgelegd in de tests |
| WebSockets en forwarded headers voor Jellyfin | ⏳ niet apart getest; afspelen via Traefik werkt (`JEL-01`, `VPN-01`) |
| `PRX-01` bewijst de routes via het labpad; het Tailscale-pad is bewezen voor `join` en `jellyfin`, niet voor alle hosts | ⏳ |
| Ongebruikte service `whoami` in `routes.yml` en container `pp-whoami` | ⏳ opruimen |

## 9. Testverwijzingen

`PRX-01` (alle routes), `PRX-02` (Jellyfin-poort), `PRX-03` (dashboard en backendpoorten), `WEB-01` en `WEB-02` (uitnodigingspagina), `IAM-01` en `IAM-02` (adminapp en headers), `MAP-01` tot `MAP-03` (wereldkaart), `FAIL-01` (uitval van Authentik). Alle in `docs/testing/acceptance-tests.md`.
