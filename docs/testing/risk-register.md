# Risicoregister

**Laatst bijgewerkt:** 08-12-2026
**Status:** bijgewerkt na de acceptatietests (27 `PASS`, 1 `FAIL`: `SEC-01`). Kans en impact zijn eigen inschattingen (laag/middel/hoog), geen metingen. Maatregelen of tests die nog niet bestaan staan als ⏳. Het register wordt per mijlpaal bijgewerkt.

Bron voor de eerste zes risico's: `docs/architecture/overview.md` §6 en `docs/network/zones-access-matrix.md`.

## 1. Register

| ID | Risico | Kans | Impact | Maatregel (huidig of gepland) | Restrisico | Status |
| --- | --- | --- | --- | --- | --- | --- |
| R01 | Eén Proxmox-host en één laag-2-segment (`vmbr0`): geen fysieke scheiding tussen de zones | hoog (feit van het ontwerp) | middel | scheiding via hostfirewalls (`FW`, `DOCKER-USER`), Docker-poortbinding (`BIND`), Traefik en Authentik; negatieve tests `SEC-01` (`FAIL`, zie R06), `PRX-02` en `PRX-03` (`PASS`); nftables actief op alle VM's | een fout in één laag geeft direct netwerkzicht op de rest; geen VLAN's | open |
| R02 | Eén identity provider (Authentik) zonder hoge beschikbaarheid | middel | hoog | fail closed (geen toegang bij uitval); test `FAIL-01` (`PASS`, 08-12-2026: `admin` en `map` geven na circa 30 s een `500`, `join` blijft `200`, nieuwe Jellyfin-logins mislukken, bestaande Jellyfin-sessie blijft werken); ⏳ back-up van de Authentik-database | uitval blokkeert alle nieuwe logins; time-out circa 30 s ⏳ | open |
| R03 | HTTP zonder TLS op Traefik (enkel poort 80) | hoog | middel | enkel lab met `.test`-domeinen; ⏳ besluitnotitie; mogelijke uitbreiding: interne CA | wachtwoorden en sessiecookies gaan onversleuteld over het labnetwerk | aanvaard in lab, niet in productie |
| R04 | Lidmaatschap van de groep `docker` geeft effectief root-rechten op de VM | middel | hoog | enkel de beheergebruiker `hengda` in de groep; SSH enkel met sleutel, wachtwoordlogin uit (`MGT-01`, `PASS`) | een gestolen beheerderssleutel betekent root | open |
| R05 | Geen centrale logging of monitoring | hoog | middel | lokale logs per container en journald; het incidentrapport (`docs/operations/incident-report.md`) toont wat wel traceerbaar is (Traefik-, Authentik- en Jellyfin-logs, in UTC) | late detectie, logs verdwijnen met de VM | aanvaard, uitbreiding mogelijk |
| R06 | Proxmox-firewall staat uit (`pve-firewall status`: `disabled`, 04-12-2026) en de webinterface `10.20.27.9:8006` is vanaf het labnetwerk bereikbaar; ook SSH `22` van de host is vanaf het lab bereikbaar (SEC-01, 08-12-2026, issue #1) | hoog | hoog | bewuste keuze: de host niet wijzigen en er geen Tailscale of andere applicatie op zetten (mondeling advies van de docent, 08-12-2026); beheerpad via `edge01` getest (`docs/operations/management-policy.md`); noodpad: console van de docent | de hostbeheerinterface blijft vanaf het labnetwerk bereikbaar (`SEC-01` `FAIL`, issue #1) | aanvaard als ontwerpkeuze, open restrisico |
| R07 | Tailscale als externe control plane: uitval of misbruik van het account raakt de VPN-toegang | laag | hoog | ACL met tags en groepen, deny by omission (F17, F19); account met MFA (⏳ bevestigen); ⏳ `tailscale-policy.md` | afhankelijk van een externe dienst | open |
| R08 | Eén beheerder en één testidentiteit per rol: geen scheiding tussen bouwen en beheren | hoog | laag | individueel project met toestemming van de docent; ⏳ schriftelijke toestemming in `docs/process/` | geen vier-ogenprincipe | aanvaard |
| R09 | Root-SSH met wachtwoord op de Proxmox-host (⏳ nog te controleren) | middel | hoog | ⏳ overstappen op sleutels, `PermitRootLogin` aanpassen | root op de host geeft toegang tot alle VM's | open |
| R10 | Schijfruimte: de VM-disks zijn thin; vullen de gasten ze volledig, dan blijft er onder de eis van 15 GB vrij | laag | middel | thin provisioning (`refreserv none`), controle met `zpool list` per mijlpaal; `PVE-01` (08-12-2026): 46 GB vrij nu, bij volledig volle gasten ongeveer 7 GiB vrij (eigen berekening); geen quota's ⏳; ISO is losgekoppeld maar niet verwijderd | extreem scenario; geen quota's | open |
| R11 | RAM-marge op de host is klein en de host heeft geen swap: een tekort geeft direct een OOM | middel | middel | `PVE-01` (08-12-2026): afzonderlijk Minecraft (`vmstat`: `si`/`so` 0, circa 2,6 GiB beschikbaar) en Jellyfin direct play (idem) gemeten; containerlimieten binnen de opdracht; ⏳ gelijktijdige piek en ballooning in de VM-opties niet gemeten | gelijktijdige belasting niet gemeten | open |
| R12 | Docker-gepubliceerde poorten omzeilen de hostfirewall (`INPUT`) | hoog (bekend Docker-gedrag) | hoog | `BIND` op het labadres en `DOCKER-USER`-regels; tests `PRX-02`, `PRX-03`, `WEB-02`, `MAP-03` (alle `PASS`) | een vergeten poort is direct bereikbaar | open |
| R13 | Identity-headers (`X-Authentik-*`) worden vertrouwd door de adminapp en kaartservice | middel | hoog | enkel `edge01` bereikt de backends; Traefik overschrijft headers; test `IAM-02`, `MAP-03` (`PASS`) | bij omzeiling van `edge01` kan een client zich voordoen als gebruiker | open |
| R14 | Jellyfin-container moet Authentik server-side bereiken voor OIDC (F25): `.test`-namen resolven niet vanzelf in containers | hoog | middel | `extra_hosts` in `media01/jellyfin/compose.yml` (`auth.pixelpeak.test` naar `10.20.27.181`); test `JEL-01` geslaagd (07-12-2026); `FAIL-01` (Authentik-uitval) geslaagd (08-12-2026); uitval van `edge01` zelf niet apart getest ⏳ | OIDC faalt als `edge01` of Traefik uitvalt; het IP is vast ingesteld | gesloten voor `JEL-01`; uitval van `edge01` ⏳ |
| R15 | Uitnodigingslinks en secrets belanden per ongeluk in Git of logs | middel | hoog | `.env.example` zonder waarden, `.gitignore`, logboekregel "geen secrets"; ⏳ controle vóór elke commit (`git diff --staged`) | menselijke fout | open |
| R16 | Gedeelde Proxmox-omgeving binnen het cluster van de docent: uitval of wijziging aan de bovenliggende laag is niet onder mijn controle | laag | middel | ⏳ snapshots (`baseline-docker`) en config-back-ups in de repository (zonder secrets) | herstel hangt af van de bovenliggende host | open |
| R17 | Proxmox-repository: enterprise-repository zonder abonnement, nachtelijke "Update package database" faalt | hoog | laag | ⏳ no-subscription-repository gebruiken en enterprise-repo uitzetten | geen automatische beveiligingsupdates tot opgelost | open |
| R18 | Beheertoegang loopt via NetBird op mijn laptop en NAT naar de pc; de SSH-regel op de VM's laat enkel `10.21.2.100` toe. Verandert dat adres of valt NetBird weg, dan is SSH onbereikbaar; alles achter de laptop deelt hetzelfde bronadres | middel | middel | noodpad: Proxmox-console van de VM's en snapshot `baseline-docker`; ⏳ bevestigen hoe `10.21.2.100` ontstaat; NetBird wordt door de docent aangeboden en valt buiten mijn beheer en buiten het ontwerp van de opdracht (Tailscale is de VPN van het project) | adresbeperking geeft geen identiteit; de sleutel blijft de echte controle | open |
| R19 | De Jellyfin-SSO-plugin is een alpha-fork van een derde partij (K0lin, 5.1.1). Het originele project is op 12-05-2026 gearchiveerd; volgens de README is er geen logout-callback en werkt SSO alleen in de webinterface en met Quick Connect | middel | middel | versie vastgepind; autorisatie ligt in Authentik (binding op `pp-media-users`, test `JEL-02`), niet in de plugin; terugval: plugin verwijderen en lokale beheerder `hengda` gebruiken; geen configuratie of secret in Git | bugs of kwetsbaarheden zonder upstream-herstel; native apps (tv, mobiel) niet via SSO | aanvaard in lab |
| R20 | OIDC-discovery en tokenverkeer lopen over HTTP: de plugin-optie *Disable OpenID HTTPS discovery* staat aan (gekoppeld aan R03) | hoog | middel | enkel lab met `.test`-domeinen; server-side verkeer van Jellyfin naar Authentik blijft op het labnetwerk via `edge01`; in productie een interne CA en de optie uit | codes en tokens gaan onversleuteld over het labnetwerk | aanvaard in lab, niet in productie |
| R21 | De lokale Jellyfin-login (wachtwoord en Quick Connect) blijft naast SSO bestaan; de lokale beheerder `hengda` omzeilt Authentik en MFA | middel | hoog | enkel `hengda` heeft een lokaal account (gebruikerslijst 07-12-2026: `hengda`, `pp-mediauser`); sterk wachtwoord buiten Git; poort 8096 enkel bereikbaar voor `edge01` (`PRX-02`); ⏳ nagaan of SSO-accounts zonder lokaal wachtwoord blijven en lokale login voor niet-beheerders uitzetten | een gestolen beheerderswachtwoord geeft Jellyfin-beheer zonder MFA | open |
| R22 | De Traefik-accesslog bewaart de volledige aanvraagregel, inclusief querystring: de OIDC-callbacks van Jellyfin en van de Authentik-outpost bevatten `code` en `state` in de log (27 regels met `code=`, 08-12-2026: 18 Jellyfin, 9 outpost) | laag | middel | autorisatiecodes zijn eenmalig en kortlevend; de log staat enkel op `edge01` (container-stdout) en is enkel leesbaar voor de beheerder (Docker-groep, `R04`); geen logs in Git of screenshots; ⏳ querystring niet loggen of de bewaring beperken, niet getest | iemand met toegang tot de log kan `state`-waarden en codes zien; een gebruikte code is waardeloos | aanvaard in lab, ⏳ afschermen |



## 2. Resterende risico's en productieverbeteringen

In productie zou ik minstens aanpassen:

- zones fysiek of via VLAN's scheiden en de Proxmox-beheerinterface op een apart beheernetwerk zetten (R01, R06);
- TLS met een interne CA op Traefik (R03);
- Authentik met hoge beschikbaarheid en back-ups van de database (R02);
- centrale logging en alerting (R05);
- rootless Docker of een andere aanpak dan beheerders in de groep `docker` (R04).

## 3. Bijwerken

- Per mijlpaal: nieuwe risico's toevoegen, status aanpassen en bij een gesloten risico het bewijs vermelden (test-ID of commit).
- Een risico wordt pas `gesloten` met verwijzing naar een geslaagde test in `docs/testing/acceptance-tests.md`.
