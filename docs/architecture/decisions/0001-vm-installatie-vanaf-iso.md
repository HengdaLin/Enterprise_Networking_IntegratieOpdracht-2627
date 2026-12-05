# 0001 VM's vanaf ISO installeren

**Status:** genomen
**Datum:** 29-11-2026 (ISO geüpload op de Proxmox-host; ⏳ exacte datum bevestigen met het logboek)

## Context
De opdracht vraagt drie Debian-VM's (`edge01`, `media01`, `game01`). De opdracht schrijft geen installatiemethode voor.

## Keuze
Elke VM is handmatig geïnstalleerd vanaf de Debian-ISO (`debian-13.2.0-amd64-DVD-1.iso`) en daarna stap voor stap geconfigureerd (netwerk, gebruiker, SSH-sleutels, Docker). De stappen staan in `docs/operations/installation-runbook.md`.

## Alternatieven
- **cloud-init-template:** sneller bij veel VM's, maar bij drie VM's levert een template weinig winst op en verbergt het de stappen die ik in de verdediging moet kunnen uitleggen.

## Gevolgen
- Elke stap is controleerbaar en gedocumenteerd in de runbook.
- Herinstallatie kost meer tijd dan met een template; de ISO blijft daarom op `local` staan (zie `docs/architecture/resource-budget.md`).
- De ISO is van de VM's losgekoppeld (`ide2: none,media=cdrom`).