# Netwerk- en IP-plan

**Laatst bijgewerkt:** 06-12-2026

## 1. Labnetwerk en adresblok

| Onderdeel | Waarde |
| --- | --- |
| Labnetwerk | `10.20.0.0/16` (`255.255.0.0`) |
| Administratief gereserveerde reeks | `10.20.27.0/24` |
| **Groepsblok groep 9** | `10.20.27.180` t.e.m. `10.20.27.189` (10 opeenvolgende adressen) |
| Masker op de VM's | `/16` (geen `/28`, `/29` of `/24`; de blokgrens is geen subnetgrens) |
| Gateway | `10.20.0.1` |
| DNS | `10.20.0.1` (statisch in `/etc/resolv.conf` op elke VM, zie runbook §5.4) |
| Bridge | bestaande `vmbr0` (geen extra bridge of VLAN, management-uplink ongewijzigd) |

## 2. Adrestoewijzing

| Host | Interface | IP-adres | Masker | MAC-adres | Opmerking |
| --- | --- | --- | --- | --- | --- |
| Proxmox-host `EnterpriseNetworking` | `vmbr0` | `10.20.27.9` | `/24` (✅ `ip -br a`, 04-12-2026) | `bc:24:11:27:e0:cc` (zelfde als `ens18`, ✅ `ip -br link`) | eigen geneste Proxmox in het cluster van de docent; adres administratief aan groep 9 toegewezen (opgave student), buiten het groepsblok; ⏳ bevestigen met de docent (opdracht §5.2) |
| gereserveerd | n.v.t. | `10.20.27.180` | `/16` | n.v.t. | vrij, binnen het groepsblok (✅ geen antwoord op `arping`, 06-12-2026, zie §5) |
| `edge01` (VM 100) | `ens18` | `10.20.27.181` | `/16` | `bc:24:11:21:f4:a9` | Traefik, DNS, Tailscale, filtering |
| `media01` (VM 101) | `ens18` | `10.20.27.182` | `/16` | `bc:24:11:5a:c6:98` | Jellyfin, Authentik, PostgreSQL, adminapp, join-page |
| `game01` (VM 102) | `ens18` | `10.20.27.183` | `/16` | `bc:24:11:f1:09:99` | Minecraft, wereldkaartbackend |
| vrij | n.v.t. | `10.20.27.184` – `10.20.27.189` | `/16` | n.v.t. | reserve (testclients, tijdelijke tests) |

Tailscale-adressen (`100.x.y.z`) staan in §7; de policy zelf staat in `docs/access/tailscale-policy.md`.

## 3. Docker-adressering

Elke VM heeft de standaard Docker-bridge `docker0` met `172.17.0.1/16` (✅ `ip -br addr show docker0` op `edge01`, `media01` en `game01`, 06-12-2026; interface `DOWN`, nog geen containers). Die overlapt niet met `10.20.0.0/16`. Eigen Docker-netwerken (applicatie, Authentik, database op `media01`) worden gedocumenteerd bij het aanmaken van de Compose-bestanden.

## 4. Bevinding: DHCP-adressen buiten het groepsblok

Op 30-11-2026 hadden `edge01`, `media01` en `game01` naast het vaste adres elk een **tweede, dynamisch adres** op `ens18`, buiten het groepsblok:

| VM | Ongewenst adres |
| --- | --- |
| `edge01` | `10.20.200.153/16` |
| `media01` | `10.20.230.16/16` |
| `game01` | `10.20.229.52/16` |

Oorzaak: de DHCP-client (`dhcpcd`) bleef actief nadat de VM op een vast adres werd gezet. **Status: opgelost.** Na een volledige herstart staat op alle drie de VM's enkel het vaste adres op `ens18` en draait `dhcpcd` niet meer (30-11-2026). Zie `docs/operations/installation-runbook.md` §5.3.

## 5. Conflictcontrole

Controle op dubbele adressen (vanaf `edge01`, met het pakket `iputils-arping`):

```bash
sudo apt install -y iputils-arping
for n in 180 182 183 184 185 186 187 188 189; do
  echo "== 10.20.27.$n"; sudo arping -c 2 -w 3 -I ens18 10.20.27.$n
done
```

Verwacht: `.182` en `.183` antwoorden met het MAC-adres van de eigen VM (zie §2), de overige adressen geven geen antwoord.

| Datum | Uitvoerder | Resultaat |
| --- | --- | --- |
| 30-11-2026 | Hengda Lin | vanaf `edge01`: voor `10.20.27.189` 0 antwoorden (adres vrij). |
| 06-12-2026 | Hengda Lin | vanaf `edge01` (`sudo arping -c 2 -w 3 -I ens18`): `10.20.27.180` en `.184` t/m `.189` 0 antwoorden (op dat moment vrij); `.182` antwoordt met `BC:24:11:5A:C6:98` (media01), `.183` met `BC:24:11:F1:09:99` (game01). |
| 06-12-2026 | Hengda Lin | vanaf `media01`: `10.20.27.181` antwoordt met `BC:24:11:21:F4:A9` (edge01). Geen adresconflict gezien. |


## 6. Architectuurafspraken

- Alle VM's delen laag-2-connectiviteit via `vmbr0`.
- `edge01` is het toegangspunt (reverse proxy en trust boundary) voor webdiensten. Het is **niet** de default gateway of NAT-router voor `media01` en `game01`.
- Statische configuratie staat in `/etc/network/interfaces` op elke VM en wordt gecontroleerd met `ip -br addr`, `ip route` en onderlinge `ping`-tests. Op 30-11-2026: ping naar de gateway en tussen de drie VM's zonder packet loss.

## 7. Tailscale-adressen (06-12-2026)

| Host | Tailnetadres | Tag |
|---|---|---|
| `edge01` | `100.99.30.35` | `tag:edge` |
| `media01` | `100.96.132.20` | `tag:media` |
| `game01` | `100.85.34.87` | `tag:game` |
| beheerpc | `100.124.14.97` | geen (gebruiker) |
| laptop (`thechineseoverlord`) | `100.68.211.65` | geen (gebruiker), beheertoestel voor de verdediging; sinds 08-12-2026 toegelaten voor SSH via `tailscale0` op `edge01`. ⏳ `media01` en `game01` nog niet |

Tailscale-adressen zijn stabiel zolang de node in de tailnet blijft; ze zijn geen deel van het LAN-plan `10.20.27.180/28`.