# PixelPeak Studios - Enterprise Networking (Hoofdstuk 11)

Integratieopdracht Enterprise Networking, VIVES Brugge, Elektronica-ICT. **Groep 9.**

> **Individueel project.** De opdracht is normaal voor een team van drie studenten. Ik heb ze alleen uitgevoerd, met toestemming van de docent, en de volledige scope gebouwd en getest (28 acceptatietests). Een schriftelijke vastlegging van die toestemming staat niet in deze repository ⏳.

## Wat is dit?

Een kleine enterprise-labomgeving voor het fictieve PixelPeak Studios, gebouwd op één Proxmox-machine met drie Debian-VM's. De omgeving toont verschillende toegangspatronen, elk met een eigen beveiligingslaag:

| Dienst | Hostname | Toegang |
|---|---|---|
| Jellyfin | `jellyfin.pixelpeak.test` | Tailscale + Traefik + Authentik OIDC |
| Authentik | `auth.pixelpeak.test` | enrollment- en loginflows, beheer alleen IT |
| Adminpagina | `admin.pixelpeak.test` | Traefik forward auth + IT-groep + TOTP |
| Uitnodigingspagina | `join.pixelpeak.test` | zonder login, lokaal en via Tailscale |
| Wereldkaart | `map.pixelpeak.test` | forward auth + groep `pp-map-viewers` |
| Minecraft | `minecraft.pixelpeak.test` | rechtstreeks lokaal of via de Tailscale-policy, TCP/25565 |

## Waar begin je?

1. **Architectuur:** `docs/architecture/overview.md` (schema en keuzes), daarna `docs/network/ip-plan.md` en `docs/network/zones-access-matrix.md`.
2. **Toegang:** `docs/access/tailscale-policy.md` (VPN), `docs/access/reverse-proxy.md` (Traefik), `docs/access/identity-access-matrix.md` (wie mag wat) en `docs/access/enrollment-lifecycle.md` (uitnodiging tot offboarding).
3. **Bewijs:** `docs/testing/acceptance-tests.md` (28 tests met uitvoering en bewijs) en `docs/testing/risk-register.md`.
4. **Hoe het gebouwd is:** `docs/operations/installation-runbook.md`, `docs/process/` (logboek, procesdossier, bijdrage en reflectie).
5. **Een probleem onderzocht:** `docs/operations/incident-report.md`.

## Architectuur in het kort

- Proxmox-host (`10.20.27.9`): geneste Proxmox van de docent, draait de drie VM's.
- `edge01` (`10.20.27.181`): hostfirewall, Tailscale, interne DNS (CoreDNS, twee views) en Traefik.
- `media01` (`10.20.27.182`): Tailscale, Jellyfin, Authentik, PostgreSQL, adminapp en uitnodigingspagina.
- `game01` (`10.20.27.183`): Tailscale, Minecraft Java-server en wereldkaartservice.

Twee onafhankelijke lagen houden de zones gescheiden: de Tailscale-policy (wie welke VM ziet) en een nftables-hostfirewall per VM (wie welke poort bereikt). Toegang tot de webdiensten loopt via Traefik op `edge01`; Authentik beslist daarna over autorisatie. Het IP-plan staat in `docs/network/ip-plan.md` (groepsblok `10.20.27.180` t.e.m. `10.20.27.189`).

## Repository-overzicht

| Map of bestand | Inhoud |
|---|---|
| `docs/architecture/` | overzicht, resourcebudget, beslissingsnotities (`decisions/`) |
| `docs/network/` | IP-plan, zones- en toegangsmatrix, Tailscale-policy (`.hujson`) |
| `docs/access/` | Tailscale-policy, reverse proxy, identity-access-matrix, enrollment-lifecycle |
| `docs/operations/` | installatierunbook, beheerbeleid, incidentrapport |
| `docs/process/` | logboek, procesdossier, bijdrage en reflectie |
| `docs/testing/` | acceptatietests, risicoregister |
| `proxmox/` | VM-inventaris en netwerkplan |
| `edge01/`, `media01/`, `game01/` | Compose-bestanden, configuratie en `firewall/nftables.conf` per VM |
| `ch11-enterprise-integratieopdracht-student.md` | de opdrachttekst |

Per dienst staat een eigen Compose-bestand in de map van de VM waarop ze draait (bijvoorbeeld `media01/authentik/compose.yml`).

## Reproduceren

1. Volg `docs/operations/installation-runbook.md` (VM's, SSH, firewall, Tailscale, Docker, daarna de diensten per VM).
2. Kopieer het `.env.example` in de betrokken map naar `.env` en vul lokaal in. `.env` staat **niet** in Git.
3. Start per Compose-bestand met `docker compose up -d`. De volgorde en de controles staan in het runbook.

## Teststatus

Overzicht per test-ID in `docs/testing/acceptance-tests.md`.
Stand op 08-12-2026: **27 van 28 tests `PASS`, 1 `FAIL`, 0 `BLOCKED`.**
De `FAIL` is `SEC-01` (issue #1): de Proxmox-host (SSH `22` en webinterface `8006`) is vanaf het labnetwerk bereikbaar. Dat is bewust niet aangepast, omdat de host in het cluster van de docent hangt en het wijzigen van het beheerpad volgens de opdracht niet mag; het risico staat in `docs/testing/risk-register.md` (R06, R09).

## Veiligheid van de repository

Geen wachtwoorden, Tailscale-keys, uitnodigingslinks, OIDC-secrets, TOTP-gegevens of ongeredigeerde publieke IP's in Git, screenshots of documentatie. Staat er toch iets in: stop, meld het, trek het secret in en documenteer het incident zonder het secret te herhalen.


## Afwijkingen van de voorgestelde structuur

- `media01/` heeft geen gezamenlijke `compose.yml`: elke dienst heeft een eigen map met een eigen Compose-bestand (`authentik/`, `jellyfin/`, `adminapp/`, `join-page/`).
- `game01/compose.yml` is de Minecraft-dienst; de configuratie loopt via `.env` en er is geen aparte map `minecraft/`.