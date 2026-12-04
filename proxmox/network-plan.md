# Proxmox-netwerkplan

**Laatst bijgewerkt:** 04-12-2026

## 1. Huidige situatie

| Onderdeel | Waarde | Status |
| --- | --- | --- |
| Bridge | één bestaande Linux-bridge `vmbr0` op de Proxmox-host | ✅ |
| Beheeradres Proxmox | `10.20.27.9:8006`, door de docent ingesteld, buiten het groepsblok, niet gewijzigd | ✅ |
| Extra bridges of VLAN's | geen aangemaakt | ⏳ bevestigen met `ip -br link` op de host |
| Management-uplink | door de docent ingesteld, ongewijzigd gelaten | ✅ |
| VM-netwerkkaarten | één VirtIO-kaart per VM op `vmbr0` (`ens18` in de VM) | ✅ |
| Subnet voor de VM's | `10.20.0.0/16`, groepsblok `10.20.27.180`–`10.20.27.189` | ✅ |
| Gateway en DNS (VM's) | `10.20.0.1`, statisch ingesteld; ping naar de gateway 0 % packet loss | ✅ |
| Masker, gateway en DNS (host) | nog niet vastgelegd | ⏳ `ip -br a` en `ip route` op de host |
| Proxmox-firewall | status nog niet gecontroleerd | ⏳ |

Adressen en MAC-adressen per VM: zie `docs/network/ip-plan.md` en `proxmox/vm-inventory.md`.

## 2. Schema (laag 2)

```text
  lab-LAN 10.20.0.0/16 (gateway 10.20.0.1)
        |
  [ uplink-NIC van de Proxmox-host ]   ⏳ naam bevestigen
        |
      vmbr0  (Linux-bridge, host-beheeradres 10.20.27.9)
     /    |    \
 edge01 media01 game01
  .181   .182   .183
```

Alle VM's zitten in hetzelfde laag-2-segment. De bridge zelf scheidt het verkeer tussen de VM's dus niet. Segmentatie moet daarom in de VM's en in de applicatielaag gebeuren.

**Huidige stand:** er is nog geen afdwinging ingesteld. Na de herstart luistert enkel SSH op TCP 22 (zie `docs/operations/installation-runbook.md`).

**Gepland:**

| Maatregel | Mijlpaal |
| --- | --- |
| hostfirewall (`nftables`) met `DOCKER-USER` | 4 |
| backendpoorten enkel binden aan het eigen labadres en alleen `edge01` toelaten | 8 |
| Traefik als enige normale ingang voor webdiensten | 8 |
| Authentik als enforcement point voor webtoegang | 9 en 10 |

De uitwerking staat in `docs/network/zones-access-matrix.md`.

## 3. Ontwerpkeuzes

- **Bestaande `vmbr0` gebruiken** in plaats van een extra bridge of VLAN: de opdracht (§5.2) schrijft dat zo voor en de management-uplink mag niet veranderen.
- **`edge01` is geen gateway of NAT-router.** Het is het toegangspunt voor webdiensten; het internetverkeer van `media01` en `game01` loopt via de labgateway `10.20.0.1`.
- **Tailscale op de drie VM's** en niet op de Proxmox-host (gepland, mijlpaal 5).

## 4. Open punten

- ⏳ Masker, gateway en DNS van de Proxmox-host vastleggen (`ip -br a`, `ip route`).
- ⏳ Naam van de uplink-NIC en bevestiging dat er geen extra bridges of VLAN's zijn (`ip -br link`).
- ⏳ Proxmox-firewallstatus noteren (Datacenter, Node en VM-niveau).