# Zones, trust boundaries en toegangsregelmatrix

**Laatst bijgewerkt:** 30-11-2026
**Status:** mijlpaal 3, stap 1 (zones, rollen, trust boundaries, enforcement points). De matrix zelf (§5) volgt in stap 2.

## 1. Zones

Alle VM's delen laag 2 (`vmbr0`, zie `proxmox/network-plan.md`). De zones zijn daarom **logisch**: ze volgen uit rol, host en identiteit en niet uit aparte netwerken. De scheiding wordt afgedwongen door de enforcement points in §4.

| Zone | Wat valt erin in dit lab | Adres of identiteit | Vertrouwen |
| --- | --- | --- | --- |
| Staff | gewone medewerkers met mediatoegang | Tailscale-gebruiker in `pp-media-users` (testidentiteit `media-user`) | beperkt: enkel Jellyfin |
| IT | IT-beheerders en hun werkstations | `pp-it-admins`, eigen werkstation en laptop (SSH-sleutels) | hoog, maar enkel waar technisch nodig |
| Media services | `media01`: Jellyfin, Authentik (server en worker), PostgreSQL, adminapp, uitnodigingspagina | `10.20.27.182` | intern; webdiensten enkel via `edge01` |
| Game | `game01`: Minecraft en wereldkaartbackend | `10.20.27.183` | intern; Minecraft ook rechtstreeks en via Tailscale |
| Management | Proxmox-webinterface (`10.20.27.9:8006`), SSH (TCP 22) op de VM's, Traefik-dashboard, Authentik-beheer | enkel IT | strikt |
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

1. **Client naar `edge01`:** de enige ingang voor webdiensten, via de labroute of via Tailscale. Poorten: ⏳ (Traefik, TLS wel of niet).
2. **`edge01` naar de backends:** enkel de noodzakelijke webbackendpoorten op `media01` en `game01`, enkel vanaf `edge01`.
3. **Authentik naar PostgreSQL:** enkel binnen een afgeschermd Docker-netwerk op `media01`; geen databasepoort op het VM-adres.
4. **Tailnet-lidmaatschap is geen toegang:** de Tailscale-policy bepaalt per node en poort wie waar mag komen (deny by omission).
5. **Authentik-groep is geen netwerktoegang:** Minecraft vraagt een aparte Tailscale-groep en een aparte whitelist-vermelding.
6. **Beheervlak:** SSH, Proxmox-webinterface en dashboards zijn enkel bereikbaar voor `it-admin`.

## 4. Enforcement points

| Code | Enforcement point | Opmerking |
| --- | --- | --- |
| `TS` | Tailscale-policy (ACL, tags, groepen) | enige functionele VPN-regel: playtesters naar `game01:25565` |
| `FW` | firewall op de VM (incl. `DOCKER-USER`-keten voor gepubliceerde Docker-poorten) | tool: ⏳ besluit (nftables of ufw) |
| `BIND` | Docker-poort enkel gebonden aan het labadres van de eigen VM | |
| `TRF` | Traefik: host-based routing en middlewares | |
| `AK` | Authentik: forward auth, OIDC, groepen, TOTP | primair enforcement point voor webtoegang |
| `MC` | Minecraft-whitelist | tweede, applicatiespecifieke controle |
| `SSH` | SSH-sleutel en account | wachtwoordlogin uit in mijlpaal 4 |

Let op: poorten die Docker publiceert omzeilen gewone hostfirewallregels in de `INPUT`-keten. Daarom bestaan `BIND` en `FW` (met `DOCKER-USER`) naast elkaar.

## 5. Toegangsregelmatrix

Minstens 12 verkeersstromen. Volgt in stap 2.

| Nr | Bron | Doel | Protocol en poort | Actie | Reden | Enforcement point | Test-ID |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |