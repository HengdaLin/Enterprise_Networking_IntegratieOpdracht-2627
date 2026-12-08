# Proxmox-netwerkplan

**Laatst bijgewerkt:** 05-12-2026

## 1. Huidige situatie

| Onderdeel | Waarde | Status |
| --- | --- | --- |
| Proxmox | geneste Proxmox VE binnen het cluster van de docent; wij zijn root op deze node | ✅ (opgave student) |
| Beheeradres | `10.20.27.9/24`, administratief aan groep 9 toegewezen door de docent | ✅ (opgave student); ⏳ vastleggen in `ip-plan.md` |
| Bridge | `vmbr0` (`bridge-ports ens18`, `bridge-stp off`, `bridge-fd 0`) | ✅ `/etc/network/interfaces` |
| Uplink-NIC | `ens18` (VirtIO, geen IP, zelfde MAC als `vmbr0`) | ✅ |
| Extra bridges of VLAN's | geen; `ip -br link` toont enkel `vmbr0` en de VM-interfaces | ✅ |
| Masker en gateway (host) | `/24`; default route via `10.20.0.1` met `onlink` (gateway buiten het `/24`) | ✅ `ip route` |
| DNS (host) | `nameserver 10.20.0.1`, `search lan` | ✅ `/etc/resolv.conf` |
| VM-netwerkkaarten | één VirtIO per VM op `vmbr0`, `firewall=1` op alle drie | ✅ `qemu-server/*.conf` |
| Proxmox-firewall | `pve-firewall status`: `disabled/running`, dus nu geen filtering | ✅ status; ✅ besluit 08-12-2026: blijft uit (zie §4) |

Adressen en MAC's per VM: zie `docs/network/ip-plan.md` en `proxmox/vm-inventory.md`.

## 2. Schema (laag 2)

```text
  lab-LAN 10.20.0.0/16 (gateway 10.20.0.1)
        |
     [ ens18 ]   uplink-NIC, bridge-poort
        |
      vmbr0   (host-adres 10.20.27.9/24)
     /    |    \
 edge01 media01 game01
  .181   .182   .183
```

Alle VM's zitten in hetzelfde laag-2-segment. De bridge scheidt het verkeer tussen de VM's niet, dus segmentatie moet in de VM's en de applicatielaag gebeuren.

**Huidige stand:** er is nog geen afdwinging ingesteld. Op de VM's luistert na de herstart enkel SSH op TCP 22 (zie `docs/operations/installation-runbook.md`). De Proxmox-firewall staat uit.

**Gepland:**

| Maatregel | Mijlpaal |
| --- | --- |
| hostfirewall (`nftables`) met `DOCKER-USER` op de VM's | 4 |
| beslissing over de Proxmox-firewall (F21b) | 4 |
| backendpoorten binden aan het eigen labadres, alleen `edge01` toelaten | 8 |
| Traefik als enige normale ingang voor webdiensten | 8 |
| Authentik als enforcement point voor webtoegang | 9 en 10 |

Uitwerking: `docs/network/zones-access-matrix.md`.

## 3. Ontwerpkeuzes

- **Bestaande `vmbr0` gebruiken** zonder extra bridge of VLAN: de opdracht (§5.2) schrijft dat voor.
- **`edge01` is geen gateway of NAT-router.** Het internetverkeer van `media01` en `game01` loopt via `10.20.0.1`.
- **Tailscale op de drie VM's** en niet op de Proxmox-host (gepland, mijlpaal 5).

## 4. Open punten

- ⏳ Proxmox-firewall: wel of niet inschakelen. Regel op poort 8006 kan onszelf buitensluiten, dus eerst een noodpad vastleggen (console via de Proxmox van de docent).
- ⏳ Toewijzing van `10.20.27.9` (buiten het groepsblok) vastleggen in `ip-plan.md`.
- ⏳ SSH naar de host gebeurt nu met root en wachtwoord; later op sleutels zetten, met het noodpad klaar.

