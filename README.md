# PixelPeak Studios - Enterprise Networking (Hoofdstuk 11)

Integratieopdracht Enterprise Networking, VIVES Brugge. **Groep 9.**

## Wat is dit?

Een kleine enterprise-labomgeving voor het fictieve PixelPeak Studios, gebouwd op één
Proxmox-machine met drie Debian-VM's. De omgeving toont vijf toegangspatronen, elk met
een eigen beveiligingslaag:

| Dienst | Hostname | Toegang |
|---|---|---|
| Jellyfin | `jellyfin.pixelpeak.test` | Tailscale + Traefik + Authentik OIDC |
| Authentik | `auth.pixelpeak.test` | enrollment- en loginflows, beheer alleen IT |
| Adminpagina | `admin.pixelpeak.test` | Traefik forward auth + IT-groep + TOTP |
| Uitnodigingspagina | `join.pixelpeak.test` | publiek in labbereik, zonder login |
| Wereldkaart | `map.pixelpeak.test` | forward auth + groep `pp-map-viewers` |
| Minecraft | `<hostname>` | rechtstreeks (lokaal) of via Tailscale-policy, TCP/25565 |

## Team

| Naam | Rol |
|---|---|
| Hengda Lin | alle rollen (individuele uitvoering) |


## Architectuur in het kort
- `proxmox VM` (`10.20.27.9`): proxmox VM
- `edge01` (`10.20.27.181`): filtering, Tailscale, interne DNS en Traefik.
- `media01` (`10.20.27.182`): Tailscale, Jellyfin, Authentik, PostgreSQL, adminapp, uitnodigingspagina.
- `game01` (`10.20.27.183`): Tailscale, Minecraft Java-server, wereldkaartservice.

Het overkoepelende architectuurschema staat in `docs/architecture/overview.md`.
Het IP-plan staat in `docs/network/ip-plan.md` (groepsblok `10.20.27.180` t.e.m. `10.20.27.189`).

## Repository-overzicht

| Map | Inhoud |
|---|---|
| `docs/architecture/` | overzicht, resourcebudget, beslissingen |
| `docs/network/` | IP-plan, zones en toegangsregelmatrix |
| `docs/access/` | Tailscale-policy, reverse proxy, identity-matrix, enrollment-lifecycle |
| `docs/operations/` | installatie-runbook, incidentrapport |
| `docs/process/` | logboek (procesdossier) |
| `docs/testing/` | acceptatietests, risicoregister |
| `proxmox/` | VM-inventaris en netwerkplan |
| `edge01/`, `media01/`, `game01/` | Compose-bestanden en configuratie per VM |
| `scripts/` | hulpscripts (o.a. VM-baseline) |

## Reproduceren

1. Volg `docs/operations/installation-runbook.md`.
2. Kopieer `.env.example` naar `.env` en vul lokaal in. `.env` staat **niet** in Git.
3. Start per VM met `docker compose up -d`.

## Teststatus

Overzicht per test-ID in `docs/testing/acceptance-tests.md`.
Stand: <x> van 28 tests PASS (bijgewerkt op <datum>).


## Veiligheid van de repository

Geen wachtwoorden, Tailscale-keys, uitnodigingslinks, OIDC-secrets, TOTP-gegevens of
ongeredigeerde publieke IP's in Git, screenshots of documentatie. Staat er toch iets in:
stop, meld het, trek het secret in en documenteer het incident zonder het secret te herhalen.