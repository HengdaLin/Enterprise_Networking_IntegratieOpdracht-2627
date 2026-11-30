# Resourcebudget

**Laatst bijgewerkt:** 30-11-2026

## 1. Beschikbaar op de Proxmox-machine

Gemeten op 29-11-2026 in de Proxmox-webinterface (versie 9.2.2, node `EnterpriseNetworking`), vóór het aanmaken van VM's:

| Resource | Totaal | Gebruikt door de host in rust |
| --- | --- | --- |
| CPU | 5 cores (Intel Core, Broadwell) | ±1,2 % |
| RAM | 14,57 GiB | 2,89 GiB (19,84 %, inclusief ZFS-cache) |
| Opslag (`/`) | 71,68 GiB | 5,32 GiB (7,42 %) |
| Swap | niet in gebruik | n.v.t. |

Screenshot: ⏳ pad toevoegen in de repository.

## 2. Toewijzing per VM

| VM | vCPU | RAM | Max. disk | Ballooning |
| --- | ---: | ---: | ---: | --- |
| `edge01` (100) | 1 | 1,5 GiB (1536 MiB) | 10 GiB | ⏳ controleren |
| `media01` (101) | 2 | 5,5 GiB (5632 MiB) | 28 GiB | ⏳ controleren |
| `game01` (102) | 2 | 3,5 GiB (3584 MiB) | 12 GiB | ⏳ controleren |
| **Totaal** | **5** | **10,5 GiB** | **50 GiB** | |

Er is geen afwijking van de richtwaarden uit de opdracht.

## 3. Marge

| Resource | Berekening | Marge |
| --- | --- | --- |
| RAM | 14,57 GiB totaal − 10,5 GiB VM's − 2,89 GiB host in rust | ≈ 1,2 GiB |
| Opslag (alle disks volledig gevuld) | 71,68 GiB − 5,32 GiB gebruikt − 50 GiB VM-disks | ≈ 16,4 GiB |

Dit zijn rekenkundige marges, geen metingen onder belasting. De ZFS-cache neemt RAM in dat bij druk wordt vrijgegeven. De opslagmarge ligt slechts ±1,4 GiB boven de vereiste 15 GB, dus:

- de installatie-ISO (enkele GiB) uit de `local`-opslag verwijderen als hij niet meer nodig is: ⏳;
- thin provisioning op `local-zfs` controleren: ⏳;
- maximaal één tijdelijke snapshot per VM en die na de test opruimen;
- vrije ruimte controleren met `zpool list` na het aanmaken van de VM's: ⏳.

## 4. Beheersregels

- Geen applicatieworkloads of containers rechtstreeks op de Proxmox-host.
- Geen geheugenovercommit die de Proxmox-host laat swappen.
- Minstens 15 GB vrije schijfruimte op de Proxmox-host.
- Geplande containerlimieten (nog niet ingesteld): Minecraft maximaal 2 GB Java-heap en 2,5 GB container-RAM, wereldkaartcontainer maximaal 256 MB RAM.

## 5. Metingen (`PVE-01`)

| Datum | Uitvoerder | Scenario | Host CPU | Host RAM | Swap | Vrije opslag | Bewijs |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 29-11-2026 | Hengda Lin | host in rust, nog geen VM's | ±1,2 % | 2,89 GiB | 0 | ≈ 66 GiB | screenshot Summary |
| ⏳ | | drie VM's actief, idle | | | | | |
| ⏳ | | Jellyfin speelt testbestand af | | | | | |
| ⏳ | | Minecraft met verbonden spelers | | | | | |
| ⏳ | | Authentik-login en forward auth | | | | | |

## 6. Conclusie (`PVE-01`)

Status: **BLOCKED**, nog niet gemeten onder belasting. Conclusie en resterende risico's: ⏳ invullen na de metingen.