# Proxmox-netwerkplan

**Laatst bijgewerkt:** 30-11-2026

## 1. Huidige situatie

| Onderdeel | Waarde |
| --- | --- |
| Bridge | één bestaande Linux-bridge `vmbr0` op de Proxmox-host (`10.20.27.9`) |
| Extra bridges of VLAN's | geen |
| Management-uplink | door de docent ingesteld, ongewijzigd gelaten |
| VM-netwerkkaarten | één VirtIO-kaart per VM op `vmbr0` (`ens18` in de VM) |
| Subnet voor de VM's | `10.20.0.0/16`, groepsblok `10.20.27.180`–`10.20.27.189` |
| Gateway en DNS | `10.20.0.1` |
| Proxmox-firewall | niet ingeschakeld (filtering gebeurt in de VM's en via Tailscale-policy) ⏳ bevestigen |

Adressen en MAC-adressen per VM: zie `docs/network/ip-plan.md` en `proxmox/vm-inventory.md`.

## 2. Schema (laag 2)

```text
        lab-LAN 10.20.0.0/16  (gateway 10.20.0.1)
                  |
        [ Proxmox-host 10.20.27.9 ]
                  |
               vmbr0
         ______|______|______
        |             |       |
     edge01        media01  game01
  10.20.27.181   .182      .183
```

Alle VM's zitten in hetzelfde laag-2-segment. Segmentatie tussen de VM's wordt dus niet door de bridge afgedwongen, maar door hostfirewalls, Docker-poortpublicatie (alleen op het labadres, alleen voor `edge01`), Traefik en Authentik. Dit wordt uitgewerkt in `docs/network/zones-access-matrix.md`.

## 3. Ontwerpkeuzes

- **Bestaande `vmbr0` gebruiken** in plaats van een extra bridge: de opdracht schrijft geen aparte netwerken voor en de management-uplink mag niet veranderen.
- **Geen NAT-router op de host:** `edge01` is het toegangspunt voor webdiensten, maar geen gateway voor de andere VM's.
- **Tailscale op de drie VM's** en niet op de Proxmox-host (gepland, mijlpaal 5).

## 4. Open punten

- Masker, gateway en DNS van de Proxmox-host zelf vastleggen: ⏳ (`ip -br a`, `ip route` op de host).
- Proxmox-firewallstatus noteren: ⏳.