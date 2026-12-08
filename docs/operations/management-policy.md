# Managementpolicy en loggingafspraken

**Laatst bijgewerkt:** 08-12-2026
**Status:** mijlpaal 4. Wat hier staat is gemeten of getest; wat nog niet bewezen is, staat als ⏳.

## 1. Managementpolicy

| Onderwerp | Afspraak | Status |
| --- | --- | --- |
| Wie beheert | enkel de rol `it-admin` (account `hengda`); gewone `media-user` en `playtester` krijgen geen SSH | ✅ `AllowUsers hengda` op alle VM's |
| Hoe | SSH met sleutel; wachtwoordlogin, root-login en X11-forwarding uit; `MaxAuthTries 3`, `LoginGraceTime 30` | ✅ getest 06-12-2026 (runbook §10) |
| Van waar | SSH (TCP 22) enkel vanaf `10.21.2.100` (nftables, `INPUT`). Dat adres is het adres van mijn laptop op het door de docent aangeboden NetBird-netwerk (ik heb enkel een toegangstoken, geen beheer); mijn vaste pc bereikt het lab via de laptop (Windows-verbindingsdeling met NAT, ⏳ bevestigen op de laptop) | ✅ actief 06-12-2026 (runbook §13); beperking: één IPv4-adres, afhankelijk van NetBird en de laptop |
| Rechten | `sudo` met wachtwoord (`sudo -n true` geeft *a password is required*) | ✅ getest `MGT-01` |
| Docker | lidmaatschap van de groep `docker` geeft effectief root; enkel de beheergebruiker | ✅ vastgelegd als risico R04 |
| Wijzigingen | vooraf snapshot (`baseline-docker`), een open sessie als vangnet, syntaxcontrole, tijdelijke activatie met rollback-timer, positieve én negatieve test, daarna vastleggen in logboek en Git | ✅ toegepast bij SSH en firewall |
| Noodpad | Proxmox-console van de VM en snapshot `baseline-docker` | ✅ snapshots bestaan (06-12-2026) |
| Proxmox-host | beheer als root op `10.20.27.9`; firewall staat uit; bewust ongewijzigd: geen Tailscale of andere applicatie op de host (mondeling advies van de docent, 08-12-2026) | ✅ beslissing; restrisico in R06 en F21b; beheerpad via `edge01` getest op 08-12-2026 (zie hieronder) |
| Beheer via Tailscale | enkel `autogroup:admin`, TCP 22, en op `edge01` enkel vanaf de beheertoestellen op `tailscale0`: de vaste pc (`100.124.14.97`) en sinds 08-12-2026 de schoollaptop (`100.68.211.65`, zelfde ownerrekening); ⏳ op `media01` en `game01` nog alleen de pc | getest op 06-12-2026 (runbook §15.4, meting 9 t/m 11); negatieve test met een tweede sleutel: `VPN-04` (`PASS`) |
| Toegang docent | de publieke SSH-sleutel van de docent staat sinds 08-12-2026 in `authorized_keys` van `hengda` op `edge01`, `media01` en `game01` (geen sleutel op de Proxmox-host); de docent kan ook via de Proxmox-console werken | ✅ sleutel toegevoegd en rechten gecontroleerd (`drwx------`, `-rw-------`); ⏳ bereikbaarheid niet getest: de hostfirewall laat SSH enkel toe vanaf vaste adressen |
| Secrets | geen secrets, tokens, uitnodigingslinks of volledige sleutelvingerafdrukken in Git of documentatie | ✅ afspraak, gecontroleerd per commit (⏳ vaste controle) |

### Beheerpad naar de Proxmox-host (08-12-2026)

De Proxmox-host (`10.20.27.9`) draait geen Tailscale-agent: de opdracht (§4.1) wil zo weinig mogelijk op de host. In plaats daarvan loopt het beheerpad via `edge01`:

1. beheertoestel (Tailscale, icloud-account) → `edge01` (`100.99.30.35`, SSH over `tailscale0`);
2. `edge01` → `10.20.27.9` over het labnetwerk (`vmbr0`), met een SSH-tunnel (`ssh -L 8006:10.20.27.9:8006`) of `ssh -J`.

Getest op 08-12-2026 (±14:55) vanaf het toestel `thechineseoverlord` (icloud-account) met alleen Tailscale: toen NetBird uitging, viel de SSH-sessie via het labpad weg (`Connection reset`), terwijl `ssh … hostname` via `100.99.30.35` `edge01` teruggaf. Daarna opende de tunnel en was de Proxmox-webinterface bereikbaar op `https://localhost:8006`. Voor die test stond het toestel eerst tijdelijk in de SSH-regel op `tailscale0` van `edge01` (alleen in het geheugen, `nft insert rule`); die tijdelijke regel is daarna verwijderd (`grep -c` gaf `0`, 08-12-2026 ±15:00). Later die dag is de laptop vast opgenomen in `/etc/nftables.conf` van `edge01` (syntaxcontrole `nft -c` gaf `SYNTAX_OK`, regel ook live toegevoegd) en is de tunnel naar `https://localhost:8006` een tweede keer geslaagd, nu zonder tijdelijke regel (08-12-2026 ±15:40).

**Afbakening.** Het pad hangt van `edge01` af: valt `edge01` weg, dan blijven het labpad (NetBird) en de console van de docent over. De labkant van de host blijft ongewijzigd, dus `SEC-01` blijft `FAIL` (R06, F21b). Root-SSH met wachtwoord op de host blijft een open punt (R09).

Bewijs: `docs/screenshots/Terminal_BEHEERPAD_edge01_hostname_via_Tailscale.png`, `docs/screenshots/Proxmox_BEHEERPAD_via_edge01_TUNNEL.png` en `docs/screenshots/Terminal_BEHEERPAD_tijdelijke_regel_toegevoegd_en_verwijderd.png` (hostsleutel en browserprofiel geredigeerd).

## 2. Loggingafspraken

| Onderwerp | Afspraak | Status |
| --- | --- | --- |
| Opslag | `journald` bewaart op schijf (`/var/log/journal` bestaat); 8 MB in gebruik op `edge01` | ✅ gemeten 06-12-2026 |
| Bewaartermijn en limiet | geen eigen `SystemMaxUse` of `MaxRetentionSec`; standaardwaarden van systemd | ⏳ eigen limiet kiezen |
| Tijd | tijdzone `Europe/Brussels`, klok gesynchroniseerd (`timedatectl`) | ✅ (runbook §6) |
| Toegang tot logs | als gewone gebruiker onvolledig; `sudo journalctl` of lidmaatschap van `adm` / `systemd-journal` | ✅ vastgesteld |
| SSH | geslaagde logins (`Accepted publickey … from <ip>`) en geweigerde pogingen (`User root … not allowed because not listed in AllowUsers`, 06-12-2026 17:12:21) staan in het journal (`journalctl -u ssh`) | ✅ gezien op `edge01`; ⏳ op `media01` en `game01` |
| Firewall | geweigerde `INPUT`-pakketten met prefix `nft-drop-in:`, maximaal 5 per minuut (`limit rate`) en broadcastruis niet gelogd | ✅ gezien in het kernellog (`journalctl -k`) |
| Containers | Docker-containerlogs en een limiet op hun grootte | ⏳ bij de Compose-bestanden |
| Traefik, Authentik | toegangs- en auditlogs (Authentik-events) | ✅ Traefik-accesslog op stdout (`docker logs pp-traefik`) en Authentik-logs zijn gebruikt in het incidentrapport; ⏳ de Authentik-events (audit) zijn niet systematisch nagekeken |
| Centraal | geen centrale logging of monitoring | risico R05, aanvaard in het lab |

## 3. Bewijs in de testdocumentatie

- Bewijs in `docs/testing/acceptance-tests.md` is beknopt en geredigeerd: relevante regels met tijdstip en de identiteit, geen volledige logs en geen sleutelvingerafdrukken.
- Een negatieve test noemt altijd ook de positieve controle (bijvoorbeeld ping slaagt terwijl poort 22 geweigerd wordt).
- Verwijzingen: `MGT-01`, `SEC-02`, `VPN-04` (alle `PASS`) en `SEC-01` (`FAIL`, issue #1).

## 4. Open punten

1. Eigen limiet en bewaartermijn voor `journald` bepalen en instellen ⏳.
2. SSH-logregels van geweigerde pogingen ook bevestigen op `media01` en `game01` ⏳.
3. Traefik en Authentik bestaan en hun logs zijn gebruikt (incidentrapport); een limiet op de grootte van containerlogs ⏳.
4. Proxmox-firewall (F21b): bewust niet ingeschakeld (besluit 08-12-2026, zie `proxmox/network-plan.md` §4) en de host niet gewijzigd (advies docent). Het beheerpad via `edge01` is getest (zie boven); de labkant van de host blijft ongewijzigd.