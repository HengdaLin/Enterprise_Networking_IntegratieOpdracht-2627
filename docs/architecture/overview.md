# Architectuuroverzicht

**Laatst bijgewerkt:** 05-12-2026
**Status:** ontwerp (mijlpaal 3). Alleen de VM-basis (Debian, netwerk, Docker) is gebouwd; Tailscale, Traefik, Authentik en de applicaties volgen in de mijlpalen 5 tot en met 10.

## 1. Overkoepelend schema

```mermaid
flowchart LR
  subgraph Clients
    K["kandidaat (Guest)"]
    M["media-user"]
    P["playtester"]
    V["map-viewer"]
    A["it-admin"]
  end

  subgraph edge["edge01 10.20.27.181 (DMZ/edge)"]
    DNS["DNS (53)"]
    TR["Traefik (80)"]
    TS1["Tailscale-node"]
  end

  subgraph media["media01 10.20.27.182 (Media services)"]
    JF["Jellyfin 8096"]
    AK["Authentik 9000"]
    ADM["adminapp 8080"]
    JOIN["join-page 8081"]
    DB[("PostgreSQL 5432, enkel Docker-netwerk")]
  end

  subgraph game["game01 10.20.27.183 (Game)"]
    MC["Minecraft 25565"]
    MAP["kaartservice 8082"]
  end

  K --> TR
  M --> TR
  V --> TR
  A --> TR
  M -. naamresolutie .-> DNS
  P == "Tailscale-policy" ==> MC
  TR --> JOIN
  TR --> JF
  TR --> ADM
  TR --> MAP
  TR -. "forward auth" .-> AK
  JF -. "OIDC" .-> AK
  AK --> DB
  A -. "SSH (sleutel)" .-> edge
  A -. "SSH (sleutel)" .-> media
  A -. "SSH (sleutel)" .-> game
```

Tekstversie, voor weergave zonder Mermaid-ondersteuning:

```text
kandidaat / media-user / map-viewer / it-admin
        |  (labroute of Tailscale, TCP 80)
        v
  edge01  [DNS 53 | Traefik 80 | Tailscale]
        |------------------> media01: join-page 8081, Jellyfin 8096,
        |                             adminapp 8080, Authentik 9000
        |                             (PostgreSQL enkel in Docker-netwerk)
        |------------------> game01 : kaartservice 8082
        +- forward auth / OIDC -> Authentik (media01)

playtester --(Tailscale-policy, TCP 25565)--> game01: Minecraft (+ whitelist)
lokale speler --(labnet, TCP 25565)---------> game01: Minecraft (+ whitelist)
it-admin --(SSH met sleutel, TCP 22)--------> edge01 / media01 / game01
```

## 2. Rol per VM

| VM | Zone | Rol | Detail |
| --- | --- | --- | --- |
| `edge01` | DMZ/edge | enige ingang voor webdiensten | Traefik, interne DNS (`pixelpeak.test`), Tailscale-node, filtering |
| `media01` | Media services | identiteit en mediadiensten | Authentik (server, worker), PostgreSQL, Jellyfin, adminapp, uitnodigingspagina, Tailscale-node |
| `game01` | Game | speldiensten | Minecraft Java (beperkte container), kaartservice, Tailscale-node |

Zones, rollen en trust boundaries: `docs/network/zones-access-matrix.md`. Adressen: `docs/network/ip-plan.md`.
Managementpolicy en loggingafspraken: `docs/operations/management-policy.md`.

## 3. Toegangspatronen (pad van gebruiker tot backend)

| Patroon | Pad | Netwerklaag | Applicatielaag |
| --- | --- | --- | --- |
| Uitnodigingspagina | kandidaat, `edge01` Traefik, `media01:8081` | firewall laat enkel `edge01` naar 8081 | geen login, statische pagina; registratie verloopt via Authentik-uitnodiging |
| Jellyfin | `media-user`, DNS, Traefik, `media01:8096` | Tailscale-policy en firewall; poort enkel vanaf `edge01` | Jellyfin-OIDC met Authentik, groep `pp-media-users` |
| Adminapp | `it-admin`, Traefik, `media01:8080` | idem | Traefik forward auth, groep `pp-it-admins`, TOTP |
| Wereldkaart | `map-viewer`, Traefik, `game01:8082` | idem | Traefik forward auth, groep `pp-map-viewers` |
| Minecraft | `playtester`, Tailscale, `game01:25565` | Tailscale-policy (aparte Minecraft-groep) | Minecraft-whitelist |

## 4. Netwerktoegang versus applicatieauthenticatie

| Vraag | Laag | Voorbeeld |
| --- | --- | --- |
| Mag deze verbinding het systeem bereiken? | netwerktoegang | Tailscale-ACL, firewall, Docker-poortbinding |
| Wie is deze gebruiker en wat mag hij? | applicatieauthenticatie | Authentik (OIDC, forward auth, groepen, TOTP), Minecraft-whitelist |

Een tailnetlid is geen geauthenticeerde gebruiker: de proxy laat hem door, maar Authentik beslist over de dienst. Omgekeerd geeft een geslaagde login geen toegang tot Minecraft: daarvoor zijn een afzonderlijke Tailscale-groep en whitelist-vermelding nodig.

## 5. Ontwerpkeuzes en alternatieven

| Keuze | Reden | Alternatief | Besluitnotitie |
| --- | --- | --- | --- |
| VM's vanaf ISO installeren, handmatig configureren | drie VM's, elke stap controleerbaar | cloud-init-template | `decisions/0001-vm-installatie-vanaf-iso.md` |
| Traefik met file provider | backends staan op andere VM's, de Docker-provider werkt enkel lokaal | Docker-provider | `decisions/0005-traefik-met-file-provider.md` |
| Authentik op `media01` | de opdracht plaatst Authentik, PostgreSQL en worker op `media01` (§5.1); het RAM-budget (5,5 GiB) volstaat naast Jellyfin volgens `PVE-01` (08-12-2026: circa 1,5 GB in gebruik in rust, geen swap) | aparte identiteits-VM, valt buiten de verplichte VM-indeling | `decisions/0006-authentik-op-media01-met-ingebouwde-outpost.md` |
| `nftables` op de VM's | pakket beschikbaar in Debian (✅ `nftables` 1.1.3, 06-12-2026); `DOCKER-USER` voor Docker-poorten | `ufw` | `decisions/0003-nftables-als-hostfirewall.md` |
| Traefik enkel op HTTP (poort 80) | lab met `.test`-domeinen; TLS is een uitbreiding | TLS met interne CA | `decisions/0007-http-zonder-tls-in-het-lab.md` |
| Jellyfin via OIDC en niet via forward auth | de opdracht schrijft OIDC voor (§6.8, door de docent goedgekeurde SSO/OIDC-plugin); forward auth is hier geen alternatief | forward auth (alleen voor adminapp en kaart) | `decisions/0008-jellyfin-oidc-met-sso-plugin-en-autorisatie-in-authentik.md` |

## 6. Resterende risico's en productieverbeteringen

- **Eén Proxmox-host, één laag-2-segment:** geen fysieke scheiding tussen de zones; de scheiding moet rusten op hostfirewalls, Docker-binding, Traefik en Authentik (nog niet ingesteld, zie `proxmox/network-plan.md`).
- **Eén identity provider (Authentik):** uitval betekent dat nieuwe logins weigeren (fail closed); geen hoge beschikbaarheid.
- **HTTP zonder TLS:** acceptabel in het lab, niet in productie.
- **Lidmaatschap van de groep `docker`** geeft effectief root-rechten op de VM.
- **Geen centrale logging of monitoring** (mogelijke uitbreiding).
- **Proxmox-firewall uit (besluit 08-12-2026):** `pve-firewall status` geeft `disabled/running`. Bewust niet ingeschakeld: zonder eigen noodpad kan een foute regel het beheer afsluiten, en §4.1 van de opdracht verbiedt wijzigingen aan de managementinterface. Restrisico `R06` en `SEC-01`; zie F21b in `docs/network/zones-access-matrix.md`.
- **Tailscale als externe control plane:** de coördinatie van de tailnet gebeurt buiten het lab; uitval of misbruik van het account raakt de VPN-toegang.

Het volledige register: `docs/testing/risk-register.md`.

