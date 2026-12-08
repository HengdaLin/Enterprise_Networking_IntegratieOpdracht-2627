# 0002 Statische DNS in `/etc/resolv.conf`

**Status:** genomen
**Datum:** 30-11-2026

## Context
Na het instellen van een vast `/16`-adres bleef de DHCP-client (`dhcpcd`) actief en kreeg elke VM een tweede, dynamisch adres. Na het verwijderen van de DHCP-client verdween ook de DNS-configuratie. De regel `dns-nameservers` in `/etc/network/interfaces` werkt alleen met het pakket `resolvconf`, dat niet geïnstalleerd is.

## Keuze
Een statisch bestand `/etc/resolv.conf` met `nameserver 10.20.0.1` (de labgateway). Gecontroleerd na een volledige herstart: het bestand bevat de nameserver en een ping naar `deb.debian.org` slaagt (zie `docs/operations/installation-runbook.md`).

## Alternatieven
- **`resolvconf` of `systemd-resolved` installeren:** extra componenten voor een eenvoudige situatie, en een extra laag die mijn netwerkdiagnose moeilijker maakt.

## Gevolgen
- Eenvoudig en controleerbaar.
- ⏳ Tailscale (mijlpaal 5) en Split DNS naar `edge01` (mijlpaal 6) kunnen `/etc/resolv.conf` wijzigen. Controleren of dat gebeurt en dit besluit dan herzien.
- De labgateway `10.20.0.1` kent `.test`-namen niet: de Jellyfin-container kon `auth.pixelpeak.test` niet oplossen (F25, R14). Opgelost met `extra_hosts` in `media01/jellyfin/compose.yml` (commit `428dcee`); de statische `resolv.conf` van de VM zelf blijft ongewijzigd.