# Proxmox-netwerkplan

**Laatst bijgewerkt:** 08-12-2026

## 1. Huidige situatie

| Onderdeel | Waarde | Status |
| --- | --- | --- |
| Proxmox | geneste Proxmox VE binnen het cluster van de docent; wij zijn root op deze node | ✅ (opgave student) |
| Beheeradres | `10.20.27.9/24`, administratief aan groep 9 toegewezen door de docent | ✅ (opgave student); ✅ vastgelegd in `ip-plan.md` |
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

**Huidige stand (08-12-2026):** op elke VM draait een `nftables`-hostfirewall (`INPUT` met policy `drop`) naast de Tailscale-policy. De backendpoorten zijn aan het eigen labadres gebonden en worden enkel voor `edge01` toegelaten. De Proxmox-firewall staat bewust uit (zie §4).

**Uitgevoerd:**

| Maatregel | Mijlpaal | Bewijs |
| --- | --- | --- |
| hostfirewall (`nftables`) op de VM's | 4 | runbook §13, `SEC-02` |
| backendpoorten binden aan het eigen labadres, enkel `edge01` toelaten | 8 | `PRX-02`, `PRX-03` |
| Traefik als enige normale ingang voor webdiensten | 8 | `PRX-01` |
| Authentik als enforcement point voor webtoegang | 9 en 10 | `IAM-03`, `JEL-02`, `MAP-02` |
| beslissing over de Proxmox-firewall (F21b) | 4 | besluit: uit (zie §4), `R06` |

⏳ `DOCKER-USER`-regels, IPv6-tests en herstarttests op `media01` en `game01` zijn niet uitgevoerd (zie `docs/architecture/decisions/0003-nftables-als-hostfirewall.md`).

Uitwerking: `docs/network/zones-access-matrix.md`.

## 3. Ontwerpkeuzes

- **Bestaande `vmbr0` gebruiken** zonder extra bridge of VLAN: de opdracht (§5.2) schrijft dat voor.
- **`edge01` is geen gateway of NAT-router.** Het internetverkeer van `media01` en `game01` loopt via `10.20.0.1`.
- **Tailscale op de drie VM's** en niet op de Proxmox-host. Het beheerpad naar de host loopt via `edge01` (zie `docs/operations/management-policy.md`).

## 4. Open punten

- ✅ Proxmox-firewall: besluit 08-12-2026 om hem **uit te laten** (`pve-firewall status`: `disabled/running`). Een foute regel op 22 of 8006 kan mij buitensluiten en ik heb geen eigen noodpad (de console staat bij de docent). Aanvaard als restrisico `R06`. ⏳ Inschakelen zou een lijst met bronadressen en een noodpad vereisen; een voorstel is uitgewerkt maar niet getest.
- ⏳ SSH naar de host gebeurt met root en wachtwoord; later op sleutels zetten, met het noodpad klaar (`R09`).
