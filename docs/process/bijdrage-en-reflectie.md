# Bijdrage en reflectie

**Teamlid:** Hengda Lin, groep 9 (individuele uitvoering met toestemming van de docent)
**Laatst bijgewerkt:** 08-12-2026

## 1. Bijdrage

Ik heb alle onderdelen zelf uitgevoerd met behulp van ai. Hieronder staat per laag wat ik gebouwd heb en waar het bewijs staat.

| Laag | Wat ik gebouwd en getest heb | Bewijs |
|---|---|---|
| VM's en netwerk | drie Debian-VM's op de Proxmox-host, IP-plan, SSH-hardening, nftables-hostfirewall per VM met rollback-procedure | `proxmox/`, `docs/network/ip-plan.md`, `docs/operations/installation-runbook.md`, `MGT-01`, `PVE-01` |
| VPN | Tailscale op de drie VM's met tags, policy met default deny, Split DNS en een eigen DNS met twee views | `docs/access/tailscale-policy.md`, `VPN-01` t.e.m. `VPN-04`, `DNS-01` |
| Reverse proxy | Traefik met bestandsprovider, forward auth, outpostpaden, security headers en backendisolatie | `docs/access/reverse-proxy.md`, `PRX-01` t.e.m. `PRX-03` |
| Identiteit | Authentik met groepen, enrollment met uitnodiging, TOTP voor beheerders en de levenscyclus (goedkeuren en offboarden) | `docs/access/identity-access-matrix.md`, `docs/access/enrollment-lifecycle.md`, `IAM-01` t.e.m. `IAM-06` |
| Applicaties | Jellyfin met SSO-plugin, Minecraft met whitelist, uitnodigingspagina, adminapp en wereldkaartservice | `JEL-01`, `JEL-02`, `MC-01`, `MC-02`, `WEB-01`, `WEB-02`, `MAP-01` t.e.m. `MAP-03` |
| Testen en documentatie | testmatrix met 28 tests en bewijs, risicoregister, incidentrapport, uitval- en herstarttest | `docs/testing/`, `docs/operations/incident-report.md`, `FAIL-01`, `SEC-01`, `SEC-02` |

Geschatte tijdsbesteding: ongeveer 24-28h in totaal.

### Gebruikte hulpmiddelen

Ik heb een AI-assistent (Claude) gebruikt als stap-voor-stap-gids voor commando's, reviews en documentatie-concepten. Alle commando's zijn door mij uitgevoerd, alle metingen en screenshots zijn van mijn eigen omgeving, en de bevindingen en beslissingen zijn de mijne. De commits waaraan de assistent bijdroeg dragen die vermelding in de commitboodschap.

## 2. Reflectie

**Wat goed werkte.**
- Elke beveiligingslaag apart testen met een negatieve en een positieve controle. Zo bleek bijvoorbeeld bij `PRX-02` dat mijn eerste firewallregel ook `edge01` blokkeerde, voordat dat in een demonstratie opdook.
- De weigering altijd in Authentik of in de firewall laten gebeuren en nooit in de applicatie zelf. Daardoor blijft het gedrag bij uitval veilig (`FAIL-01`).
- Eerlijk blijven over wat niet gelukt of niet gemeten is (`SEC-01` als `FAIL`, ⏳-punten in plaats van gokken).

**Wat ik achteraf anders zou doen.**
- Het bewijs per stap meteen vastleggen en de acceptatietests elke week uitvoeren, in plaats van het grootste deel pas in de laatste dagen.
- De bereikbaarheid van de Proxmox-host (`SEC-01`) al in het begin met de docent bespreken, zodat daarover geen open vraag meer was bij de afronding.
- Tekstbestanden en configuratie vanaf het begin laten bewaken met `.gitattributes` en de codering controleren na elke automatische bewerking; een scriptfout beschadigde ooit de codering van een testdocument en kostte tijd om te herstellen.
- De loginfouten van de Jellyfin-SSO-plugin sneller systematisch onderzoeken met de logs van alle lagen naast elkaar (zie het incidentrapport) in plaats van instellingen te raden.
- Een interne certificaatautoriteit voor TLS, en gelijktijdige belasting (Minecraft en Jellyfin samen) meten.

## 3. Resterende risico's en verbeteringen voor productie

Zie `docs/testing/risk-register.md` §2. Samengevat: zones fysiek of met VLAN's scheiden en de Proxmox-beheerinterface op een apart beheernetwerk zetten (R01, R06), TLS met een interne CA (R03), Authentik met hoge beschikbaarheid en back-ups (R02), centrale logging (R05) en een aanpak zonder beheerders in de groep `docker` (R04).
