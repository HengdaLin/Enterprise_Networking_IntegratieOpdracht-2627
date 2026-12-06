# 0003 – nftables als hostfirewall op de VM's

**Datum:** 06-12-2026
**Status:** aanvaard

## Context

Alle VM's delen laag 2 (`vmbr0`). De scheiding tussen de zones moet dus door hostfirewalls komen (`docs/network/zones-access-matrix.md`, enforcement point `FW`). Docker publiceert poorten buiten de gewone `INPUT`-keten om; daarvoor bestaat de keten `DOCKER-USER`.

## Besluit

`nftables` met een eigen tabel `inet pixelpeak` naast de Docker-tabellen. In deze mijlpaal: enkel `INPUT` met policy `drop`. Gepubliceerde containerpoorten worden later afgedwongen met `DOCKER-USER` (bestaat al, nog leeg) en Docker-poortbinding (`BIND`).

## Waarom

- Het pakket is standaard beschikbaar in Debian 13 (`nftables` 1.1.3, gemeten).
- Eén eigen tabel is afzonderlijk te controleren, te testen en te verwijderen zonder Docker aan te raken.
- Docker gebruikt zelf iptables-nft (`iptables v1.8.11 (nf_tables)`); `DOCKER-USER` is daar het bedoelde koppelpunt.

## Alternatieven

- `ufw`: eenvoudiger, maar verbergt de regels en gaat minder goed samen met Docker.
- `iptables` rechtstreeks: werkt, maar nftables is de standaard in Debian 13.

## Gevolgen en risico's

- `flush ruleset` mag nooit gebruikt worden (wist de Docker-tabellen).
- SSH is beperkt tot één beheeradres: een adreswijziging sluit buiten; noodpad is de Proxmox-console en een snapshot `baseline-docker`.
- Wijzigingen worden eerst tijdelijk geactiveerd met een rollback-timer.
- ⏳ `DOCKER-USER`-regels, IPv6-tests en herstarttests op `media01` en `game01`.