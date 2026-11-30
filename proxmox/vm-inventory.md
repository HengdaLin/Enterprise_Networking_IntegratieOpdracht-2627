# VM-inventaris

**Laatst bijgewerkt:** 30-11-2026

## 1. Proxmox-host

| Eigenschap | Waarde |
| --- | --- |
| Node | `EnterpriseNetworking` |
| Beheeradres | `10.20.27.9` (webinterface op poort 8006, door de docent ingesteld) |
| Versie | Proxmox VE 9.2.2 |
| Resources | 5 cores, 14,57 GiB RAM, 71,68 GiB opslag (`local`, `local-zfs`) |
| Bridge | `vmbr0` |

## 2. Virtuele machines

| VMID | Hostname | Rol | vCPU | RAM | Disk (`local-zfs`) | IP-adres | MAC-adres |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 100 | `edge01` | filtering, Tailscale, DNS, Traefik | 1 | 1536 MiB | 10 GiB | `10.20.27.181/16` | `bc:24:11:21:f4:a9` |
| 101 | `media01` | Tailscale, Jellyfin, Authentik, PostgreSQL, adminapp, join-page | 2 | 5632 MiB | 28 GiB | `10.20.27.182/16` | `bc:24:11:5a:c6:98` |
| 102 | `game01` | Tailscale, Minecraft Java, wereldkaartservice | 2 | 3584 MiB | 12 GiB | `10.20.27.183/16` | `bc:24:11:f1:09:99` |

## 3. Instellingen per VM

| Instelling | Waarde |
| --- | --- |
| Besturingssysteem | Debian 13 (`trixie`), `/etc/debian_version` meldt 13.8 op alle drie de VM's, kernel `6.12.118+deb13-amd64` |
| Installatiemedium | `debian-13.2.0-amd64-DVD-1.iso`, met netwerkmirror `deb.debian.org` |
| Netwerk | VirtIO op `vmbr0`, interface `ens18`, vast adres in `/etc/network/interfaces`, gateway en DNS `10.20.0.1`, statische `/etc/resolv.conf` |
| High Availability | uitgeschakeld (single-node, geen cluster) |
| Beheeraccount | `hengda` met `sudo`; SSH-sleutellogin actief, wachtwoordlogin uitzetten: gepland voor week 4 |
| Docker | Docker Engine 29.10.1 (build c48360f) met Docker Compose v5.8.1 (officiële Docker-repository) |
| Tijd | `Europe/Brussels`, NTP actief |

## 4. Wijzigingen na installatie

- Vaste adressen achteraf ingesteld omdat de installatie op DHCP stond. Zie `docs/operations/installation-runbook.md` §5.
- `deb cdrom:`-bron in APT uitgeschakeld op `game01`.
- Tijdelijke DHCP-adressen buiten het groepsblok verdwenen na een volledige herstart: zie `docs/network/ip-plan.md` §4.
- DNS handmatig ingesteld in `/etc/resolv.conf` na het verdwijnen van de DHCP-client: zie `docs/operations/installation-runbook.md` §5.4.