# Resourcebudget

**Laatst bijgewerkt:** 04-12-2026.

## 1. Beschikbaar op de Proxmox-machine

Gemeten op 29-11-2026 in de Proxmox-webinterface (versie 9.2.2, node `EnterpriseNetworking`), vóór het aanmaken van VM's:

| Resource | Totaal | Gebruikt door de host in rust |
| --- | --- | --- |
| CPU | 5 cores (Intel Core, Broadwell) | ±1,2 % |
| RAM | 14,57 GiB | 2,89 GiB (19,84 %, inclusief ZFS-cache) |
| Opslag (`/`) | 71,68 GiB | 5,32 GiB (7,42 %) |
| Swap | niet in gebruik | n.v.t. |

Gemeten op 04-12-2026, met de drie VM's aangemaakt (`zpool list`):

| Resource | Totaal | Gebruikt | Vrij |
| --- | --- | --- | --- |
| ZFS-pool `rpool` | 74 G | 17,9 G | 56,1 G |

De opslagwaarde van 120,13 GiB in de Proxmox-webinterface (Datacenter, Summary) is waarschijnlijk `local` en `local-zfs` samen, terwijl ze dezelfde pool delen (⏳ eigen afleiding). De bron voor vrije ruimte is daarom `zpool list` en `zfs list`. 

Screenshots: ⏳ paden toevoegen in de repository.

## 2. Toewijzing per VM

| VM | vCPU | RAM | Max. disk | Ballooning |
| --- | ---: | ---: | ---: | --- |
| `edge01` (100) | 1 | 1,5 GiB (1536 MiB) | 10 GiB | niet ingesteld (geen balloon-regel in de config); ⏳ effect bevestigen in de GUI |
| `media01` (101) | 2 | 5,5 GiB (5632 MiB) | 28 GiB | niet ingesteld (geen balloon-regel in de config); ⏳ effect bevestigen in de GUI |
| `game01` (102) | 2 | 3,5 GiB (3584 MiB) | 12 GiB | niet ingesteld (geen balloon-regel in de config); ⏳ effect bevestigen in de GUI |
| **Totaal** | **5** | **10,5 GiB** | **50 GiB** | |

Er is geen afwijking van de richtwaarden uit de opdracht.

## 3. Marge

| Resource | Berekening | Marge |
| --- | --- | --- |
| RAM | 14,57 GiB totaal − 10,5 GiB VM's − 2,89 GiB host in rust | ≈ 1,2 GiB |
| Opslag (worst case: alle VM-disks volledig gevuld) | `zfs list` 04-12-2026: 53,8 G vrij; VM-disks gebruiken 8,74 G van 50 G virtueel; ISO 3,8 G | ≈ 12,5 G met ISO, ≈ 16,3 G zonder (eigen berekening) |

Dit zijn rekenkundige marges, geen metingen onder belasting. De ZFS-cache neemt RAM in dat bij druk wordt vrijgegeven.

De eis (minstens 15 GB vrij op de Proxmox-host) is op 04-12-2026 gemeten gehaald: 56,1 G vrij (`zpool list`). Alleen in het extreme scenario waarin alle VM-disks volledig vollopen (50 G virtueel, nu 8,74 G in gebruik) zakt de vrije ruimte naar ≈ 12,5 G met de ISO en ≈ 16,3 G zonder (eigen berekening). Daarom:

- de installatie-ISO (3,8 G) blijft bewust op `local` staan voor een eventuele herinstallatie; hij is op 04-12-2026 van alle drie de VM's losgekoppeld (`ide2: none,media=cdrom`, ✅ gecontroleerd in `/etc/pve/qemu-server/*.conf`). Verwijderen zodra de vrije ruimte onder 25 G komt (eigen drempel) of als dat nodig is voor de eis;
- thin provisioning op `local-zfs`: ✅ `refreserv none` op alle VM-disks (`zfs list`, 04-12-2026);
- maximaal één tijdelijke snapshot per VM en die na de test opruimen;
- vrije ruimte controleren met `zpool list` bij elke mijlpaal en na het toevoegen van grote data (Jellyfin-testmedia, Minecraft-wereld): ⏳.

## 4. Beheersregels

- Geen applicatieworkloads of containers rechtstreeks op de Proxmox-host.
- Geen geheugenovercommit die de Proxmox-host laat swappen.
- Minstens 15 GB vrije schijfruimte op de Proxmox-host.
- Geplande containerlimieten (nog niet ingesteld): Minecraft maximaal 2 GB Java-heap en 2,5 GB container-RAM, wereldkaartcontainer maximaal 256 MB RAM.

## 5. Metingen (`PVE-01`)

| Datum | Uitvoerder | Scenario | Host CPU | Host RAM | Swap | Vrije opslag | Bewijs |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 29-11-2026 | Hengda Lin | host in rust, nog geen VM's | ±1,2 % | 2,89 GiB | 0 | ≈ 66 GiB | screenshot Summary |
| 04-12-2026 | Hengda Lin | drie VM's actief, nog geen applicatiecontainers (⏳ bevestigen) | 3 % | 4,98 GiB volgens GUI; `free -h`: 5,2 Gi gebruikt, 9,4 Gi beschikbaar | 0 (`swapon --show` leeg) | 56,1 G (`zpool list`) | Datacenter Summary, `free -h` |
| ⏳ | | Jellyfin speelt testbestand af | | | | | |
| ⏳ | | Minecraft met verbonden spelers | | | | | |
| ⏳ | | Authentik-login en forward auth | | | | | |

## 6. Conclusie (`PVE-01`)

Status: **BLOCKED**, nog niet gemeten onder belasting. Conclusie en resterende risico's: ⏳ invullen na de metingen.