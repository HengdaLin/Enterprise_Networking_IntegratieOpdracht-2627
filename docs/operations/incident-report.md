# Incidentrapport: Jellyfin-SSO-login mislukt, onderzoek over meerdere lagen

**Datum:** 07-12-2026, 19:22 tot 19:39 UTC (20:22 tot 20:39 lokale tijd)
**Status:** opgelost; `JEL-01` en `JEL-02` slagen (zie `docs/testing/acceptance-tests.md`)
**Betrokken lagen:** DNS in de container, Traefik op `edge01`, Authentik (OIDC-provider), Jellyfin-SSO-plugin
**Tijden:** logs staan in UTC; de lokale tijd (Brussel, UTC+1) is een uur later.

## 1. Symptoom en impact

Na het installeren van de SSO-plugin mislukte het aanmelden op `http://jellyfin.pixelpeak.test` met de knop "Sign in with SSO": de gebruiker kwam na de Authentik-login niet in Jellyfin terecht. Jellyfin bleef alleen bruikbaar met het lokale beheerdersaccount. Impact: geen enkele SSO-gebruiker kon Jellyfin gebruiken, dus `JEL-01` kon niet slagen. Er was geen dataverlies en geen ongeoorloofde toegang: de fout bleef aan de veilige kant.

## 2. Verwachte werking

```text
browser -> DNS (Split DNS) -> edge01 -> Traefik -> Jellyfin
   -> doorverwijzing naar Authentik (login, binding op pp-media-users)
   -> terugkeer met een code naar Jellyfin
   -> Jellyfin wisselt de code server-side in (POST /application/o/token/)
   -> Jellyfin vraagt gebruikersgegevens op (GET /application/o/userinfo/)
   -> sessie als pp-mediauser
```

Het server-side verkeer van Jellyfin naar Authentik loopt via `auth.pixelpeak.test`, dus via Traefik op `edge01` (`10.20.27.181`), en komt via de route `authentik` bij Authentik op `10.20.27.182:9000`.

## 3. Hypothesen, in de volgorde van de keten

| # | Hypothese | Uitkomst |
| --- | --- | --- |
| H1 | De container kan `auth.pixelpeak.test` niet oplossen | **uitgesloten als oorzaak.** Wel een echt risico: de container gebruikt een resolver die doorvraagt aan de host (`10.20.0.1`), en die kent `pixelpeak.test` niet. Dit was al opgelost vóór de fouten (zie §4 en §6) |
| H2 | Traefik blokkeert of verkeerd routeert het server-side verkeer | **uitgesloten:** de aanvragen komen in de accesslog aan op router `authentik@file`, backend `10.20.27.182:9000`; de statuscodes `400` en `403` zijn antwoorden van Authentik zelf (Authentik logt dezelfde aanvragen op dezelfde seconde); bij een Traefik-fout zou `502` of `504` verschijnen |
| H3 | Authentik weigert de client bij het inwisselen van de code | **bevestigd:** token-eindpunt `400`, Jellyfin meldt `invalid_client` |
| H4 | De code zelf is ongeldig | **vastgesteld, oorzaak niet bepaald ⏳:** token-eindpunt `400`, Jellyfin meldt `invalid_grant` |
| H5 | Authentik weigert het opvragen van gebruikersgegevens | **bevestigd:** userinfo-eindpunt `403`, Jellyfin meldt `userinfo endpoint: Forbidden` |
| H6 | De groepsbinding op `pp-media-users` weigert de gebruiker | **uitgesloten:** die weigering verschijnt als "Permission denied" op het autorisatiescherm van Authentik (zie `JEL-02`), niet als `400` of `403` op het token- of userinfo-eindpunt |

De oorzaken zaten alle in één laag (de pluginconfiguratie), maar de symptomen en het onderzoek liepen over meerdere lagen: pas met de logs van Jellyfin, Traefik en Authentik naast elkaar viel te zien dat de aanvragen Authentik wel bereikten en daar werden geweigerd.

## 4. Gebruikte commando's, logs en events

**Jellyfin** (`docker logs pp-jellyfin | grep -E "OidcClient|SSO_Auth" | grep -E "ERR|WRN"`):

```text
[19:24:06] ERR OidcClient: Error redeeming code: invalid_client / Client authentication failed (...)
[19:28:16] ERR OidcClient: Error redeeming code: invalid_grant / The provided authorization grant or refresh token is invalid, expired, revoked, ...
[19:28:26] ERR OidcClient: Error contacting userinfo endpoint: Forbidden
[19:32:22] ERR ... userinfo endpoint: Forbidden        [19:32:34] idem
[19:36:32] ERR ... invalid_grant                       [19:36:45] ERR ... userinfo Forbidden
[19:39:02] ERR ... invalid_grant
```

**Traefik-accesslog** op `edge01` (`docker logs pp-traefik | grep -E "/application/o/(token|userinfo)/" | grep -vE '" 200 '`) en de **Authentik-serverlog** op `media01` (`docker compose logs server --since 96h | grep ... | grep -vE '"status": 200'`) tonen dezelfde aanvragen, bron `10.20.27.182` (Jellyfin):

| Tijd (UTC) | Aanvraag | Traefik | Authentik | Jellyfin meldt |
| --- | --- | --- | --- | --- |
| 19:24:06 | POST token | `400` (226 bytes) | `400` | `invalid_client` |
| 19:28:16 | POST token | `400` (282 bytes) | `400` | `invalid_grant` |
| 19:28:26 | GET userinfo | `403` | `403` | `userinfo: Forbidden` |
| 19:32:22 | GET userinfo | `403` | `403` | `userinfo: Forbidden` |
| 19:32:34 | GET userinfo | `403` | `403` | `userinfo: Forbidden` |
| 19:36:32 | POST token | `400` (282 bytes) | `400` | `invalid_grant` |
| 19:36:45 | GET userinfo | `403` | `403` | `userinfo: Forbidden` |
| 19:39:02 | POST token | `400` (282 bytes) | `400` | `invalid_grant` |
| 19:39:07 | GET userinfo | `200` | `200` | geslaagd |

Het antwoord van de eerste fout is korter (226 bytes) dan dat van de volgende `400`'s (282 bytes), in lijn met twee verschillende foutmeldingen.

**DNS in de container** (H1), vandaag gemeten op `media01`:

```text
docker exec pp-jellyfin cat /etc/resolv.conf     nameserver 127.0.0.11   (ExtServers: host 10.20.0.1)
cat /etc/resolv.conf   (host)                    nameserver 10.20.0.1
docker exec pp-jellyfin getent hosts auth.pixelpeak.test      10.20.27.181    auth.pixelpeak.test
docker inspect pp-jellyfin (ExtraHosts)          ["auth.pixelpeak.test:10.20.27.181"]
docker exec pp-adminapp  (zonder extra_hosts)    socket.gaierror: [Errno -2] Name does not resolve
```

De `extra_hosts`-regel is op 07-12-2026 om 19:32 lokale tijd gecommit (`428dcee`) en de container is om 18:32 UTC opnieuw aangemaakt, dus vóór de eerste fout van 19:24 UTC. De oorspronkelijke fout (lege `getent`-uitvoer vóór de oplossing) is niet in een log bewaard, omdat de container is vervangen; daarom is dezelfde omstandigheid vandaag opnieuw aangetoond met de adminapp.

## 5. Root cause

1. **`invalid_client`:** de providerinstellingen (client-id en secret) waren niet in de plugin opgeslagen, waardoor Authentik de client niet herkende en het token-eindpunt `400` gaf.
2. **`userinfo: Forbidden`:** in de plugin ontbrak de scope `openid profile email`, waardoor Authentik het opvragen van gebruikersgegevens met `403` weigerde.
3. **`invalid_grant`:** oorzaak niet vastgesteld ⏳. Mogelijk een code die al gebruikt of verlopen was bij een herhaalde poging; dat is niet gemeten.

Beide vastgestelde oorzaken zijn configuratiefouten in de plugin, niet in Traefik, Authentik of DNS.

## 6. Oplossing

| Oorzaak | Oplossing |
| --- | --- |
| `invalid_client` | provider in de plugin opnieuw ingevuld en opgeslagen; client-id en secret blijven buiten Git |
| `userinfo: Forbidden` | scope `openid profile email` ingevuld |
| DNS in de container (risico H1, vooraf opgelost) | `extra_hosts: "auth.pixelpeak.test:10.20.27.181"` in `media01/jellyfin/compose.yml`, zodat het server-side verkeer via Traefik op `edge01` loopt |

Een afzonderlijke vondst tijdens dezelfde sessie: het loginscherm van Authentik toonde niets van de eigen applicaties omdat alle grant types aanstonden en het veld *Group* van de applicatie als toegangsregel werd gebruikt. De grant types zijn beperkt tot *Authorization Code* en *Refresh token*; de toegang staat in de binding op `pp-media-users` (runbook §18.5).

## 7. Postchecks

- Vanaf 19:39:07 UTC geeft elke `token`- en `userinfo`-aanvraag `200`; in de Authentik-log van de laatste 96 uur staat na 19:39:02 geen enkele niet-200 meer voor die twee eindpunten.
- `JEL-01`: aangemeld als `pp-mediauser` via SSO, testbestand speelt af (`PASS`).
- `JEL-02`: `pp-playtester` zonder `pp-media-users` wordt door Authentik geweigerd (`PASS`).
- `PRX-01`: alle routes antwoorden zoals bedoeld.
- `getent hosts auth.pixelpeak.test` in de Jellyfin-container geeft `10.20.27.181`.

## 8. Preventieve maatregel

- DNS-afhankelijkheid van de container vastgelegd in de compose (`extra_hosts`) en in het risicoregister (R14).
- Na elke wijziging aan de pluginconfiguratie meteen een testlogin uitvoeren en de Jellyfin-log controleren op `OidcClient`-fouten.
- Scopes, redirect-URI en grant types staan in `docs/operations/installation-runbook.md` §18.5, zodat de configuratie reproduceerbaar is.

## 9. Preventieve opvolging

- ⏳ De pluginconfiguratie staat buiten Git (secret). Een checklist met de niet-geheime instellingen bijhouden in het runbook.
- ⏳ Een controle toevoegen die vanuit de container `auth.pixelpeak.test` oplost en de OIDC-discovery opvraagt.
- ⏳ De oorzaak van `invalid_grant` vaststellen bij een volgende ingreep in de pluginconfiguratie.
- Het IP-adres in `extra_hosts` is vast: verandert `edge01` van adres, dan breekt de login (R14).