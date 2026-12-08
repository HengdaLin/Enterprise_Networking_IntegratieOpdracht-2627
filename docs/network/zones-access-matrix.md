# Zones, trust boundaries en toegangsregelmatrix

**Laatst bijgewerkt:** 08-12-2026
**Status:** matrix met 26 regels (F01 t/m F25 en F21b). F25 is opgelost (`extra_hosts` in de Jellyfin-compose, `JEL-01` `PASS`); F21b blijft open (`SEC-01` `FAIL`, issue #1). Poorten en firewalltool zijn bevestigd in de Compose- en firewallbestanden (`PRX-03`).

## 1. Zones

Alle VM's delen laag 2 (`vmbr0`, zie `proxmox/network-plan.md`). De zones zijn daarom **logisch**: ze volgen uit rol, host en identiteit en niet uit aparte netwerken. De scheiding wordt afgedwongen door de enforcement points in §4.

| Zone | Wat valt erin in dit lab | Adres of identiteit | Vertrouwen |
| --- | --- | --- | --- |
| Staff | gewone medewerkers met mediatoegang | gewone tailnetgebruiker of lab-client; de Authentik-groep `pp-media-users` bepaalt pas na login wat hij mag (testidentiteit `media-user`) | beperkt: enkel Jellyfin |
| IT | IT-beheerders en hun werkstations | `pp-it-admins`, eigen werkstation en laptop (SSH-sleutels) | hoog, maar enkel waar technisch nodig |
| Media services | `media01`: Jellyfin, Authentik (server en worker), PostgreSQL, adminapp, uitnodigingspagina | `10.20.27.182` | intern; webdiensten enkel via `edge01` |
| Game | `game01`: Minecraft en wereldkaartbackend | `10.20.27.183` | intern; Minecraft ook rechtstreeks en via Tailscale |
| Management | Proxmox-webinterface (`10.20.27.9:8006`), SSH (TCP 22) op de VM's, Traefik-dashboard, Authentik-beheer | enkel IT | strikt (doel; Proxmox-firewall bewust uit, zie R06 en proxmox/network-plan.md) |
| Guest | niet-vertrouwde toestellen en kandidaat-playtesters zonder account | geen identiteit | geen |
| DMZ/edge | `edge01`: Traefik, interne DNS, Tailscale-node | `10.20.27.181` | enige ingang voor webdiensten |

## 2. Rollen (bronnen in de matrix)

| Rol | Beschrijving | Identiteit |
| --- | --- | --- |
| `kandidaat` | wil playtester worden, nog geen account | geen (Guest) |
| `pending` | geregistreerd via uitnodiging, nog zonder rechten | Authentik `pp-pending-players` |
| `media-user` | medewerker met Jellyfin-toegang | Authentik `pp-media-users` |
| `playtester` | extern, mag enkel Minecraft | Authentik `pp-playtesters` en Tailscale Minecraft-groep (afzonderlijk toegekend) |
| `map-viewer` | mag de wereldkaart bekijken | Authentik `pp-map-viewers` |
| `it-admin` | beheerder | Authentik `pp-it-admins`, SSH-sleutel, TOTP |

Een gebruiker mag meerdere goedgekeurde groepen combineren. Lidmaatschap van één groep geeft geen toegang tot de diensten van een andere groep.

## 3. Trust boundaries

1. **Client naar `edge01`:** de enige ingang voor webdiensten, via de labroute of via Tailscale. Poorten: TCP 80 (Traefik `web`), TLS op 443 optioneel later (voorlopige keuze); DNS op UDP/TCP 53.
2. **`edge01` naar de backends:** enkel de noodzakelijke webbackendpoorten op `media01` en `game01`, enkel vanaf `edge01`.
3. **Authentik naar PostgreSQL:** enkel binnen een afgeschermd Docker-netwerk op `media01`; geen databasepoort op het VM-adres.
4. **Tailnet-lidmaatschap is geen toegang:** de Tailscale-policy bepaalt per node en poort wie waar mag komen (deny by omission).
5. **Authentik-groep is geen netwerktoegang:** Minecraft vraagt een aparte Tailscale-groep en een aparte whitelist-vermelding.
6. **Beheervlak:** SSH, Proxmox-webinterface en dashboards horen enkel bereikbaar te zijn voor `it-admin` (doel; per component nog af te dwingen, zie F21b en mijlpaal 4).

## 4. Enforcement points

| Code | Enforcement point | Opmerking |
| --- | --- | --- |
| `TS` | Tailscale-policy (ACL, tags, groepen) | enige functionele VPN-regel: playtesters naar `game01:25565` |
| `FW` | firewall op de VM (incl. `DOCKER-USER`-keten voor gepubliceerde Docker-poorten) | nftables, besluit `docs/architecture/decisions/0003-nftables-als-hostfirewall.md`; `INPUT` actief op alle VM's (06-12-2026); gepubliceerde backendpoorten worden afgedwongen met regels in de eigen `forward`-keten (8096, 9000, 8080 en 8081 op `media01`, 8082 op `game01`, enkel bron `edge01`; `PRX-02`, `PRX-03`, `WEB-02`, `MAP-03`), `DOCKER-USER` wordt niet gebruikt |
| `BIND` | Docker-poort enkel gebonden aan het labadres van de eigen VM | |
| `TRF` | Traefik: host-based routing en middlewares | |
| `AK` | Authentik: forward auth, OIDC, groepen, TOTP | primair enforcement point voor webtoegang |
| `MC` | Minecraft-whitelist | tweede, applicatiespecifieke controle |
| `SSH` | SSH-sleutel en account | wachtwoordlogin uit in mijlpaal 4 |

`BIND` bepaalt op welke interface een poort luistert. "Enkel vanaf `edge01`" komt van `FW` (`DOCKER-USER`).

Let op: poorten die Docker publiceert omzeilen gewone hostfirewallregels in de `INPUT`-keten. Daarom bestaan `BIND` en `FW` (met `DOCKER-USER`) naast elkaar.

## 5. Toegangsregelmatrix

Standaardregel: wat hier niet als `Allow` staat, wordt geweigerd (deny by omission). Backendpoorten (8081, 8082) zijn voorstellen, te bevestigen bij het schrijven van de Compose-bestanden.

| Nr | Bron | Doel | Protocol en poort | Actie | Reden | Enforcement point | Test-ID |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F01 | Guest (kandidaat) | `edge01`, host `join.pixelpeak.test` | TCP 80 | Allow | publieke uitnodigingspagina, geen login | `FW`, `TRF` | `WEB-01` |
| F02 | `edge01` | `media01` join-pagebackend | TCP 8081 | Allow (enkel vanaf `edge01`) | Traefik routeert naar de statische pagina | `FW`, `BIND` | `WEB-02` |
| F03 | Guest (kandidaat met uitnodiging) | `edge01`, host `auth.pixelpeak.test` | TCP 80 | Allow, Authentik valideert de uitnodiging | zelfregistratie enkel met geldige, tijdsgebonden uitnodiging; ongeldige of hergebruikte wordt geweigerd | `TRF`, `AK` | `IAM-03`, `IAM-04` |
| F04 | `media-user` (labroute of Tailscale) | `edge01`, host `jellyfin.pixelpeak.test` | TCP 80 | Allow na Authentik-login (OIDC) | medewerker kijkt media; netwerktoegang (labroute of tailnet) is geen toegang op zich | `TS` (enkel Tailscale-pad), `TRF`, `AK` | `VPN-01`, `JEL-01`, `PRX-01` |
| F05 | `edge01` | `media01` Jellyfin | TCP 8096 | Allow (enkel vanaf `edge01`) | Traefik is de enige route naar Jellyfin | `FW`, `BIND` | `PRX-01` |
| F06 | Staff, Guest, `playtester` (eindgebruikers) | `media01` Jellyfin rechtstreeks | TCP 8096 | Deny | geen omweg langs Traefik en Authentik | `FW`, `BIND` | `PRX-02` |
| F07 | `playtester` (zonder mediagroep) | `edge01`, host `jellyfin.pixelpeak.test` | TCP 80 | Deny door Authentik | playtester bereikt de proxy maar krijgt geen Jellyfin | `AK` | `JEL-02`, `VPN-04` |
| F08 | `edge01` (Traefik forward auth) | `media01` Authentik (server en outpost) | TCP 9000 | Allow (enkel vanaf `edge01`) | forward auth en OIDC | `FW`, `BIND` | `PRX-01`, `IAM-01` |
| F09 | Authentik (server, worker) | PostgreSQL op `media01` | TCP 5432, enkel binnen Docker-netwerk | Allow | enige client van de database | Docker-netwerk | `PRX-03` |
| F10 | alle andere bronnen (andere containers, `edge01`, `game01`, eindgebruikers) | PostgreSQL op `media01` | TCP 5432 | Deny | database niet breed bereikbaar, geen poort op het VM-adres | Docker-netwerk, `FW`, `BIND` | `PRX-03` |
| F11 | `it-admin` (labroute of Tailscale) | `edge01`, host `admin.pixelpeak.test` | TCP 80 | Allow na Authentik, groep `pp-it-admins` en TOTP | beheerder gebruikt de adminapp | `TS` (enkel Tailscale-pad), `TRF`, `AK` | `IAM-01` |
| F12 | `edge01` | `media01` adminapp | TCP 8080 | Allow (enkel vanaf `edge01`) | adminapp enkel via forward auth | `FW`, `BIND` | `IAM-01`, `PRX-03` |
| F13 | client met zelf meegestuurde `X-Authentik-*`-header | `edge01` naar adminapp en kaartservice | TCP 80 | Deny (header omzeilt forward auth niet) | identity-headers komen alleen van de vertrouwde proxy | `TRF`, `AK` | `IAM-02`, `MAP-03` |
| F14 | `map-viewer` (labroute of Tailscale) | `edge01`, host `map.pixelpeak.test` | TCP 80 | Allow na Authentik en groep `pp-map-viewers` | kaart bekijken | `TS` (enkel Tailscale-pad), `TRF`, `AK` | `MAP-01` |
| F15 | `edge01` | `game01` kaartservice | TCP 8082 | Allow (enkel vanaf `edge01`) | kaartbackend enkel via Traefik | `FW`, `BIND` | `MAP-03` |
| F16 | aangemelde gebruiker zonder `pp-map-viewers` | `edge01`, host `map.pixelpeak.test` | TCP 80 | Deny door Authentik | least privilege | `AK` | `MAP-02` |
| F17 | `playtester` (Tailscale) | `game01` (eigen Tailscale-node) | TCP 25565 | Allow, Minecraft-whitelist blijft tweede controle | enige functionele Tailscale-regel voor externe spelers | `TS`, `MC` | `VPN-02`, `MC-01` |
| F18 | lokale speler (labnetwerk) | `game01` | TCP 25565 | Allow, whitelist | lokale directe toegang | `MC`, `FW` | `MC-01` |
| F19 | `media-user` en niet-toegelaten externe gebruiker, **via Tailscale** | `game01` (Tailscale-node) | TCP 25565 | Deny | medewerkers mogen niet automatisch op Minecraft | `TS` | `VPN-03`, `MC-02` |
| F20 | iedereen | `game01` RCON | TCP 25575 | Deny | RCON uitgeschakeld, poort gesloten | `MC`, `FW` | `MC-02` |
| F21 | Guest | interne backendpoorten op `media01` en `game01` | TCP 5432, 8080, 8081, 8082, 8096, 9000 | Deny | Guest bereikt geen interne zone | `FW`, `BIND` | `SEC-01` |
| F21b | Guest, Staff, `playtester` (labnetwerk) | Proxmox-webinterface `10.20.27.9:8006` | TCP 8006 | bewust ongewijzigd (advies docent, 08-12-2026); `SEC-01` `FAIL`, issue #1: webinterface en SSH van de host zijn vanaf het lab bereikbaar; beheerpad via `edge01` | eigen geneste Proxmox; `pve-firewall status`: `disabled` (04-12-2026); regel zetten kan onszelf buitensluiten, dus eerst noodpad vastleggen | Proxmox-firewall (indien ingeschakeld) | `SEC-01`, `SEC-02` |
| F22 | Staff, `playtester` | SSH, Traefik-dashboard, Authentik-beheer | TCP 22, dashboardpoort, Authentik-beheer | Deny | geen beheerinterfaces voor niet-IT; SSH via Tailscale geweigerd door `TS`, via het labadres geweigerd door `SSH` zonder account en sleutel | `TS`, `FW`, `SSH`, `AK` | `SEC-02`, `VPN-04` |
| F23 | `it-admin` (werkstation, sleutel) | `edge01`, `media01`, `game01` | TCP 22 | Allow met geldig account en sleutel | beheer waar technisch nodig | `FW`, `SSH` | `MGT-01` |
| F24 | clients (labnetwerk en Tailscale Split DNS) | `edge01` DNS | UDP en TCP 53 | Allow | namen voor Jellyfin, kaart en Minecraft | `FW`, `TS` | `DNS-01` |
| F25 | `media01` (Jellyfin-container) | `edge01`, host `auth.pixelpeak.test` | TCP 80 | Allow, opgelost met `extra_hosts` (`media01/jellyfin/compose.yml`) | Jellyfin haalt OIDC-discovery en tokens server-side op via de Authentik-URL | `FW`, `TRF` | `JEL-01`, `FAIL-01` |

Aanvullende regels:

- **Tailnet-lidmaatschap is geen toegang:** een tailnetlid bereikt enkel de nodes en poorten die zijn beleid toestaat (F04, F11, F14, F17, F23); al het andere wordt geweigerd (`TS`, `VPN-03`, `VPN-04`).
- **`pending`-account:** `pp-pending-players` krijgt geen Jellyfin-, kaart-, Minecraft- of beheertoegang (`AK`, `TS`, `MC`, test `IAM-05`).
- **Uitval van Authentik:** nieuwe logins, adminapp en kaart weigeren veilig (fail closed, `TRF`, `AK`); de statische uitnodigingspagina (F01) blijft bereikbaar (test `FAIL-01`).
- **Minecraft via het labadres:** er bestaat geen Tailscale-regel voor lokaal verkeer (F18); daar bepaalt enkel de Minecraft-whitelist (`MC`) wie binnenkomt.

## 6. Luisterpoorten per VM (doel voor de firewall)

| VM | Poort | Doel | Wie mag erbij |
| --- | --- | --- | --- |
| `edge01` | TCP 80 | Traefik | labroute en Tailscale |
| `edge01` | UDP en TCP 53 | interne DNS | labnetwerk en Tailscale |
| `edge01` | TCP 22 | SSH | enkel account en sleutel van `it-admin`; via Tailscale enkel wat de policy toestaat (`VPN-04`) |
| `media01` | TCP 8096, 9000, 8080, 8081 | Jellyfin, Authentik, adminapp, uitnodigingspagina | enkel `edge01` |
| `media01` | TCP 5432 | PostgreSQL | niemand op het VM-adres (enkel Docker-netwerk) |
| `media01` | TCP 22 | SSH | enkel account en sleutel van `it-admin`; via Tailscale enkel wat de policy toestaat (`VPN-04`) |
| `game01` | TCP 25565 | Minecraft | lokaal en playtesters via Tailscale |
| `game01` | TCP 8082 | kaartservice | enkel `edge01` |
| `game01` | TCP 25575 | RCON | gesloten |
| `game01` | TCP 22 | SSH | enkel account en sleutel van `it-admin`; via Tailscale enkel wat de policy toestaat (`VPN-04`) |



## 7. Testdekking

De matrix verwijst naar deze test-ID's: `WEB-01`, `WEB-02`, `IAM-01` tot en met `IAM-05`, `VPN-01` tot en met `VPN-04`, `JEL-01`, `JEL-02`, `PRX-01` tot en met `PRX-03`, `MAP-01` tot en met `MAP-03`, `MC-01`, `MC-02`, `SEC-01`, `SEC-02`, `MGT-01`, `DNS-01` en `FAIL-01`.

Niet in de matrix, omdat het geen netwerkverkeer is: `PVE-01` (resourcebudget) en `IAM-06` (lifecycle, zie `docs/access/enrollment-lifecycle.md`).