# Procesdossier en eigen oplossing

**Project:** PixelPeak Studios, Enterprise Networking (hoofdstuk 11), groep 9
**Uitvoerder:** Hengda Lin (individueel project, zie `docs/process/bijdrage-en-reflectie.md`)
**Laatst bijgewerkt:** 08-12-2026

Dit dossier beschrijft hoe de oplossing stap voor stap tot stand kwam (opdracht §9.1). Het is geen kopie van documentatie: de technische details staan in het runbook, de tests en de matrices; hier staat de volgorde, het waarom, wat misliep en hoe ik bepaalde dat een laag klaar was.

Geen secrets, tokens, uitnodigingslinks of ongeredigeerde publieke IP's in dit dossier. Wat niet bewezen is, staat met ⏳.

## 1. Leeswijzer en afspraken

| Wat | Waar |
| --- | --- |
| Dagelijks verslag van keuzes en fouten | `docs/process/logbook.md` |
| Stap-voor-stap installatie en metingen | `docs/operations/installation-runbook.md` |
| Besluiten met alternatieven | `docs/architecture/decisions/` (0001 t/m 0008) |
| Testbewijs per test-ID | `docs/testing/acceptance-tests.md` |
| Risico's en resterende risico's | `docs/testing/risk-register.md` |
| Het ene incident | `docs/operations/incident-report.md` |
| Bijdrage en reflectie | `docs/process/bijdrage-en-reflectie.md` |

Werkwijze die ik elke laag heb aangehouden:

1. Eerst meten wat er is (read-only), dan wijzigen.
2. Vóór een firewallwijziging een vangnet: rollbacktimer, open sessie, snapshot `baseline-docker`, Proxmox-console als noodpad.
3. Elke negatieve test krijgt een positieve controle (anders bewijst een mislukte verbinding niets).
4. Alleen bewezen feiten in de documentatie; de rest als gepland of ⏳.
5. Kleine commits met een beschrijvende boodschap, geen secrets in Git (`.env` in `.gitignore`, `.env.example` zonder waarden).

**Afwijking van de opdracht (eerlijk vermeld):** de opdracht vraagt per mijlpaal een herkenbare Git-tag of release. Ik heb geen wekelijkse tags bijgehouden; de voortgang staat in de commitgeschiedenis (zie §2) en in het logboek. Voor de indiening komt er één release `v1.0-indiening` ⏳.

## 2. Chronologie in één oogopslag

De repository is aangemaakt op 30-11-2026. De entries van 28 en 29-11 zijn achteraf uit mijn notities opgenomen (zo staat het ook in het logboek). Het zwaartepunt van het werk viel op 04 t/m 08-12-2026.

| Datum | Laag | Wat | Commits (selectie) |
| --- | --- | --- | --- |
| 28–30-11 | VM's en netwerk | Proxmox bekeken, drie Debian 13-VM's, vaste IP's, DHCP-client en DNS opgelost, Docker | (notities, achteraf in `c838ca2` en volgende) |
| 04–05-12 | Architectuur | Proxmox-host en netwerkplan, resourcebudget, zones, toegangsmatrix, besluiten 0001–0002 | `b135077`, `599b5c2`, `83195ef`, `5b4ce28` |
| 06-12 (ochtend) | Netwerk | `arping`-controle, IP-plan, runbook | `0eef744`, `1cc9d43`, `a26f434` |
| 06-12 | Beheer | testmatrix en risicoregister, snapshots, SSH-hardening, `MGT-01` | `6b2ba20`, `2d22758`, `493ba14`, `c7d5ae8`, `ed556ed` |
| 06-12 | Hostfirewall | nftables op alle VM's, besluit 0003, managementpolicy | `89af092`, `0357c12`, `4168698`, `d49eaef` |
| 06-12 | VPN | Tailscale-baseline, tags, policy, besluit 0004 | `bba1510`, `1dc3d28`, `ce8c450`, `6046c8a` |
| 06-12 | Game en DNS | Minecraft, `group:minecraft`, Split DNS, `VPN-02`, `VPN-03`, `MC-02`, `DNS-01` | `19efbdc`, `73f06c8`, `3b90fb8`, `db13b4a`, `946489f` |
| 06-12 | Webbasis | images op digest, Jellyfin, poortbeperking, Traefik | `455f6c9`, `c4e1dbf`, `cdba2bf`, `91ac9dd`, `fd8c979` |
| 07-12 | Identity | Authentik, forward auth, uitnodigingspagina, adminapp, enrollment | `76ff03b`, `a22f2af`, `7cfb719`, `e5a65a8`, `4637df2`, `f28c7eb` |
| 07-12 | Applicaties | wereldkaart, Jellyfin-OIDC, Tailscale-bewijs, lifecycle | `1d80c14`, `2baead2`, `bdfa450`, `428dcee`, `91daaf3`, `e09bfae`, `34adf15`, `dde8966` |
| 07–08-12 | Tests | `PRX-01`, `PRX-03`, `SEC-01`, `SEC-02`, `FAIL-01`, `PVE-01` | `a40cf72`, `89f7b5a`, `1f2d622`, `89a7f44`, `a6bce2f` |
| 08-12 | Documentatie | identity-access-matrix, reverse-proxy, security headers, incidentrapport, README | `b100982`, `939d6f3`, `3335995`, `cfbe786`, `101f3fe`, `d148b6a` |

Opmerking over de volgorde: ik heb de lagen niet in de volgorde van de weekplanning van de opdracht (§8) gebouwd. Omdat ik individueel en in een korte periode werkte, heb ik Minecraft en Split DNS vóór Traefik gezet; ze hadden alleen Tailscale nodig. Mijlpaal 7 (VPN-securityanalyse) heb ik niet als aparte stap uitgewerkt: de padmeting (DERP eerst, daarna direct pad) staat in runbook §15.4 ⏳ een volledige NAT/relay-analyse en zichtbaarheidstabel is niet apart gemaakt.

## 3. Bouwvolgorde per laag

Per laag: wat is gebouwd en in welke volgorde, welke keuzes, welke problemen, en de controle waarmee ik bepaalde dat de laag klaar was voor de volgende.

### 3.1 VM's en Proxmox

**Volgorde**

1. Beginsituatie van de Proxmox-host vastgelegd (5 CPU's, 14,57 GiB RAM, nog geen VM's).
2. Drie Debian 13-VM's (`edge01`, `media01`, `game01`) aangemaakt en vanaf ISO geïnstalleerd.
3. Resourcebudget gecontroleerd tegen de werkelijke configuratie (5 vCPU, 10,5 GiB RAM, 50 GiB virtuele disk); ISO losgekoppeld.
4. Baseline-snapshots `baseline-docker` op de drie VM's vóór het hardenen.

**Keuzes**

- ISO-installatie en daarna handmatig verder in plaats van cloud-init of een template: bij drie VM's is een extra laag niet nodig en blijft elke stap controleerbaar (`docs/architecture/decisions/0001-vm-installatie-vanaf-iso.md`).
- ISO losgekoppeld maar niet verwijderd: de eis van minstens 15 GB vrij was al gehaald (56,1 G vrij); alleen in het extreme scenario waarin alle disks volledig vollopen zakt de vrije ruimte eronder (R10, eigen berekening).

**Problemen en bijsturing**

- Netwerkmirror niet gekozen bij twee VM's en netwerk niet handmatig ingesteld: opgelost met *Go Back* en achteraf statisch instellen.
- Aanname dat de Proxmox-host door de docent beheerd wordt bleek fout: het is mijn eigen geneste Proxmox waar ik root ben; `proxmox/network-plan.md` is herschreven.

**Controle voor de volgende stap**

- `qm config`, `zpool list`, `free -h` tegen het budget. Later onder belasting: `PVE-01` (08-12-2026, `PASS`, inclusief herstartproef van de drie VM's).
- Referenties: `docs/architecture/resource-budget.md`, `proxmox/vm-inventory.md`, `PVE-01`, commit `a6bce2f`.

### 3.2 Netwerk en beheer

**Volgorde**

1. Vaste `/16`-adressen `.181` t/m `.183`.
2. IP-conflictcontrole met `arping` voor het hele groepsblok.
3. SSH-sleutels, `sudo`, APT en tijd; daarna SSH-hardening met drop-in `10-hardening.conf`.
4. Hostfirewall nftables (eigen tabel `inet pixelpeak`, `INPUT` policy `drop`, SSH enkel vanaf het beheerwerkstation).
5. Later: `forward`-keten per VM voor backendpoorten, enkel vanaf `edge01`.

**Keuzes**

- Statische `/etc/resolv.conf` in plaats van `resolvconf`: één DNS-server, dus geen extra pakket (besluit `0002`, titel in de repo nog gelijk aan 0001, zie §7).
- nftables als hostfirewall, naast de Tailscale-policy (twee onafhankelijke lagen) en met opzet geen `flush ruleset`, om de Docker-tabellen niet te wissen (`0003-nftables-als-hostfirewall.md`).
- SSH enkel met sleutel, `AllowUsers hengda`, root-login uit.

**Problemen en bijsturing**

| Probleem | Oorzaak | Oplossing |
| --- | --- | --- |
| Tweede, dynamisch adres en `dhcpcd` na verloop van tijd | `networking` herstarten stopt een reeds draaiende DHCP-client niet | volledige herstart van elke VM (bewezen met `ip -br addr`, `pgrep dhcpcd`) |
| `ping` faalde met *Temporary failure in name resolution* | `dhcpcd` schreef vroeger de `nameserver`-regel | statische `resolv.conf` (runbook §5.4) |
| `sshd -t` en `systemctl restart networking` faalden als gewone gebruiker | vereist root | als root uitgevoerd |
| `apt update` faalde op `game01` | `cdrom://`-bron zonder Release-bestand | regel uitgecommentarieerd |
| `docker run` gaf *permission denied* | groepswijziging werkt pas na opnieuw inloggen | opnieuw ingelogd |
| nftables-regel buiten de chain geplaatst (Tailscale-stap) | typefout | `nft -c -f` ving het op vóór activering |

**Controle voor de volgende stap**

- Negatieve en positieve SSH-tests: sleutellogin slaagt, wachtwoord en root geven `Permission denied (publickey)`; TCP 22 vanaf een andere VM is dicht, met positieve controle via ping (`MGT-01`, commit `ed556ed`).
- Firewall pas definitief na bewezen rollback-timer en herstartproef; `inet pixelpeak` en de Docker-tabellen bestaan na herstart nog.
- Referenties: `docs/network/ip-plan.md`, runbook §5–§13, `docs/operations/management-policy.md`, tests `MGT-01`, `SEC-02`.

### 3.3 VPN (Tailscale) en Minecraft

**Volgorde**

1. Tags `tag:edge`, `tag:media`, `tag:game` en een baselinepolicy (alleen `autogroup:admin` naar TCP 22) met policytests.
2. Tailscale op de drie VM's; SSH via `tailscale0` in nftables.
3. Minecraft op `game01` via Compose (vanilla 26.3, whitelist, `online-mode`, geen RCON, resource-limieten).
4. `group:minecraft` met één grant naar `tag:game` op TCP/25565.
5. Split DNS: twee CoreDNS-containers op `edge01` (labview en Tailscale-view), Split DNS in de console enkel voor `pixelpeak.test`.

**Keuzes**

- Standaard weigeren met tags per rol; Tailscale SSH uit, zodat de eigen SSH-hardening niet omzeild wordt (besluit `0004`).
- Twee enforcementlagen voor elke dienst: de Tailscale-policy én de nftables-regel. Beide moeten openstaan (runbook §15.4, metingen 9 en 10).
- Geen RCON: de whitelist is daardoor handwerk, maar er is geen extra aanvalsvlak. Bewuste keuze, handwerk gedocumenteerd (`enrollment-lifecycle.md`).
- Een eigen interne DNS zonder open resolver (`Query refused` voor externe namen) in plaats van publieke DNS-records.

**Problemen en bijsturing**

- Een `accept`-regel van de policytest per ongeluk in `grants` geplaatst; hersteld.
- Container gestart met de placeholder uit `.env`; een gewijzigd `.env` wordt pas toegepast na `docker compose up -d` (opnieuw aanmaken).
- Zonder grant ziet een node de andere niet (`no matching peer`): eerst als fout gelezen, daarna als bewijs gebruikt dat de policy werkt.

**Controle voor de volgende stap**

- `VPN-02` (playtester bereikt `game01:25565`), `VPN-03` (gewone gebruiker bereikt het niet), `MC-02` (niet-toegelaten gebruiker en RCON), `DNS-01` (Split DNS); later `MC-01` met een echte client en weigering van een niet-gewhitelistte speler.
- Referenties: `docs/access/tailscale-policy.md`, `docs/network/tailscale-policy.hujson`, runbook §15–§17, commits `1dc3d28`, `19efbdc`, `73f06c8`, `db13b4a`.

### 3.4 Reverse proxy (Traefik) en backendisolatie

**Volgorde**

1. Jellyfin op `media01` (digest, niet-root, limieten); poort 8096 enkel bereikbaar vanaf `edge01` via de `forward`-keten (`PRX-02`).
2. Traefik 3.8.0 op `edge01`: file provider, dashboard en API uit, geen Docker-socket, poort 80 op het lab- en het Tailscale-adres, `aliasHeadersStrategy=delete`.
3. Latere routes: `auth`, `admin`, `join`, `map` met forward auth waar nodig; security headers op `join`, `admin` en `map` (08-12).
4. Backendpoorten 8080, 8081, 8082, 9000 telkens enkel vanaf `edge01`.

**Keuzes**

- Traefik met file provider en zonder Docker-socket: geen container met rechten over de Docker-daemon (besluit `0005`).
- Alle images op digest vastgepind voor reproduceerbaarheid.
- Geen TLS: enkel lab met `.test`-domeinen; bewust aanvaard, zie `0007` en risico's R03/R20.
- Geen CSP en geen HSTS (HSTS betekent niets zonder TLS): `docs/access/reverse-proxy.md` §5.1.

**Problemen en bijsturing**

| Probleem | Oorzaak | Oplossing |
| --- | --- | --- |
| Eerste `forward`-regel blokkeerde ook de antwoordpakketten | regel op `ct original` raakte beide richtingen | `ct direction original` toegevoegd |
| Docker-poort ging langs `INPUT` | gepubliceerde Docker-poorten vallen niet onder `INPUT` | `forward`-regels en binding op het labadres |
| Gebruikers-ID 1001 i.p.v. 1000 | Jellyfin kon niet in `/config` schrijven | UID/GID aangepast |
| Over Tailscale faalde de verbinding naar poort 80 | grant voor TCP 80 ontbrak in de policy; het labpad werkte meteen | grant toegevoegd (twee aparte lagen) |
| `routes.yml` op `edge01` had CRLF (78 CR's); `sed`-aanpassingen deden niets | Windows-regeleindes | `sed -i 's/\r$//'`, daarna aanpassing; `.gitattributes` bestaat al sinds `b39367f` voor `.conf` |

**Controle voor de volgende stap**

- `PRX-01` (alle routes naar de bedoelde backend), `PRX-02`, `PRX-03` (poortscan en dashboard), `WEB-02`, `MAP-03` (spoofing en directe toegang); de header-controle met `curl` vóór en na de middleware.
- Referenties: `docs/access/reverse-proxy.md`, runbook §18–§19, commits `fd8c979`, `cdba2bf`, `cfbe786`.

### 3.5 Identiteit (Authentik)

**Volgorde**

1. Firewall voor poort 9000 eerst, dan Authentik 2026.11.0 (server, worker, PostgreSQL) met limieten: de eerste bezoeker van de setup-flow wordt `akadmin`, dus de poort mocht nog niet breed open staan.
2. Vijf groepen (`pp-pending-players`, `pp-playtesters`, `pp-map-viewers`, `pp-media-users`, `pp-it-admins`) en vijf testidentiteiten.
3. Forward auth via de ingebouwde outpost (`/outpost.goauthentik.io/auth/traefik`), routes voor outpost met prioriteit 100.
4. Adminapp achter forward auth met TOTP voor `pp-it-admins`.
5. Uitnodigingsflow (enrollment) met geldige, tijdsgebonden en eenmalige uitnodiging; pending account zonder rechten.
6. Jellyfin-OIDC met de fork van K0lin (5.1.1); toegang via de binding op de Authentik-applicatie.
7. Lifecycle: goedkeuren en offboarden over Authentik, Tailscale-groep en whitelist.

**Keuzes**

- Authentik op `media01` (de opdracht plaatst het daar, §5.1) met de ingebouwde outpost in plaats van een aparte outpost-container; minder containers is mijn eigen afweging voor het RAM-budget, dat ik daarna meette (`PVE-01`) (besluit `0006`).
- Forward auth voor `admin` en `map`; geen forward auth op Jellyfin, want Jellyfin doet zelf OIDC via de plugin, zoals de opdracht voor die route vraagt (§6.5, besluit `0008`).
- Autorisatie in Authentik (bindings), niet in de Jellyfin-plugin: de plugin is een alpha-fork van een derde partij (R19).
- Fail closed: bij uitval van Authentik geeft Traefik een foutcode in plaats van inhoud (`FAIL-01`).

**Problemen en bijsturing**

| Probleem | Oorzaak | Oplossing |
| --- | --- | --- |
| 503 bij eerste start | databasemigraties | wachten |
| Setup-flow eindigde met "Something went wrong" | avatar-fout (`AttributeError`), `akadmin` was wel aangemaakt | logs gelezen i.p.v. de foutpagina te geloven |
| Lege provider na mislukte wizard | eerste poging mislukt | wees verwijderd |
| `invalid_client` in Jellyfin | providerconfiguratie in de plugin niet opgeslagen | opnieuw opgeslagen en gecontroleerd |
| `Error contacting userinfo endpoint: Forbidden` | scope leeg | `openid profile email` ingevuld |
| Containers vonden `auth.pixelpeak.test` niet | Docker-resolver kent `.test` niet (F25, R14) | `extra_hosts` naar `edge01` (commit `428dcee`) |
| `MC_WHITELIST` verwijdert nooit iets | de variabele voegt alleen toe | offboarden vraagt een ingreep op `whitelist.json` (gedocumenteerd) |
| Identity-matrix claimde dat een testidentiteit niet in `pp-map-viewers` zat | AI-concept niet tegen de echte Authentik-gegevens gecontroleerd | screenshot toonde het lidmaatschap; groep verwijderd en `MAP-02` opnieuw uitgevoerd |

Het ene incident (Jellyfin-SSO-login mislukte op 07-12-2026, 19:22–19:39 UTC) staat uitgewerkt in `docs/operations/incident-report.md`, met hypothesen, bewijs en root causes.

**Controle voor de volgende stap**

- `IAM-01` t/m `IAM-06`, `JEL-01`, `JEL-02`, `MAP-01` t/m `MAP-03`, `FAIL-01`.
- Referenties: `docs/access/identity-access-matrix.md`, `docs/access/enrollment-lifecycle.md`, runbook §18.5, §20, §21, commits `76ff03b`, `4637df2`, `f28c7eb`, `91daaf3`, `dde8966`.

### 3.6 Applicaties

| Applicatie | Waar | Toegang | Tests |
| --- | --- | --- | --- |
| Uitnodigingspagina (nginx-unprivileged, poort 8081) | `media01` | publiek, zonder login; backend enkel vanaf `edge01` | `WEB-01`, `WEB-02` |
| Adminapp (Python, poort 8080) | `media01` | forward auth, `pp-it-admins`, TOTP | `IAM-01`, `IAM-02` |
| Jellyfin (poort 8096) | `media01` | OIDC via Authentik, binding `pp-media-users` | `JEL-01`, `JEL-02`, `VPN-01`, `VPN-04` |
| Wereldkaart (generator, poort 8082) | `game01` | forward auth, `pp-map-viewers` | `MAP-01`, `MAP-02`, `MAP-03` |
| Minecraft (25565) | `game01` | Tailscale-groep plus whitelist | `VPN-02`, `VPN-03`, `MC-01`, `MC-02` |

Keuze voor de wereldkaart: een statische kaartservice met een generator in plaats van een live kaartplugin, zodat de backend zelf geen identiteit hoeft te beoordelen. Dat past bij de zwakte die ik wilde afdekken: de backend vertrouwt niets uit headers, enkel `edge01` bereikt hem.

### 3.7 Tests en integratie

**Volgorde**

1. Testmatrix met 28 tests opgesteld op 06-12 met status `BLOCKED` (commit `6b2ba20`), zodat ik wist wat ik moest bewijzen.
2. Tests uitgevoerd zodra de laag bestond; tussentijds bewijs opgeruimd bij het vastleggen van `PASS` (bv. `fd0d423`, `15d52b8`).
3. Eind: resource- en negatieve tests (`PVE-01`, `SEC-01`, `SEC-02`, `FAIL-01`) op 08-12.

**Stand op 08-12-2026:** 28 tests, 27 `PASS`, 1 `FAIL` (`SEC-01`, bewust niet op `PASS` gezet; issue #1: de Proxmox-host, poorten 22 en 8006, is vanaf het labnetwerk bereikbaar), 0 `BLOCKED`.

**Waarom `SEC-01` `FAIL` blijft:** de test bewijst dat de VM's goed afgeschermd zijn, maar de Proxmox-host zelf (F21b) is dat niet. Dat is geen testfout maar een ontwerpbevinding. Een regel op de host kan mezelf buitensluiten en de Proxmox-firewall staat bewust uit (`pve-firewall status: disabled`). Het mondelinge advies van de docent (08-12-2026) was de host zo weinig mogelijk te wijzigen en er geen Tailscale of andere applicatie op te zetten. Daarom loopt het beheer naar de host via `edge01` (SSH-tunnel over Tailscale, getest op 08-12-2026) en blijft de labkant ongewijzigd. Het restrisico staat in R06 en R09.

**Controles bij elke test:** datum en uitvoerder, precondities en identiteit, concrete actie, verwacht, werkelijk, status, beknopt en geredigeerd bewijs, issue-verwijzing. Schermafbeeldingen zijn bijgesneden (geen adresbalken met `client_id`, `state`, `code` of gebruikers-ID's) en staan in `docs/screenshots/`.

## 4. Belangrijkste ontwerpkeuzes

| # | Keuze | Waarom | Alternatief | Bewijs en verwijzing |
| --- | --- | --- | --- | --- |
| 1 | ISO-installatie, handmatig | drie VM's, elke stap controleerbaar | cloud-init, template | `0001` |
| 2 | Statische `resolv.conf` | één DNS-server | `resolvconf` | `0002`, runbook §5.4 |
| 3 | nftables per VM naast Tailscale-policy | twee onafhankelijke lagen | alleen Tailscale-ACL | `0003`, `VPN-04` |
| 4 | Tailscale default deny met tags | least privilege per rol | allow-all, Tailscale SSH | `0004`, `VPN-03` |
| 5 | Traefik file provider, geen Docker-socket | geen container met daemon-rechten | Docker provider met labels | `0005`, `PRX-01` |
| 6 | Authentik op `media01`, ingebouwde outpost | plaatsing volgens opdracht §5.1; geen aparte outpostcontainer (eigen afweging, RAM) | aparte outpost, aparte identiteits-VM | `0006`, `IAM-01`, `FAIL-01`, `PVE-01` |
| 7 | HTTP zonder TLS in het lab | `.test`-domeinen, geen publieke CA | interne CA | `0007`, R03, R20 |
| 8 | Jellyfin via OIDC-plugin, autorisatie in Authentik | opdracht §6.5/§6.8 vraagt OIDC voor Jellyfin; de weigering hoort in Authentik, niet in de alpha-plugin | forward auth voor Jellyfin (eigen afweging: dubbel en minder geschikt voor clients buiten de browser) | `0008`, `JEL-02`, R19 |
| 9 | Backends enkel bereikbaar vanaf `edge01` | de proxy is het enige toegangspunt | open poorten met applicatielogin | `PRX-03`, `WEB-02`, `MAP-03` |
| 10 | Geen RCON | kleiner aanvalsvlak | RCON met sterk wachtwoord | `MC-02` |
| 11 | Images op digest | reproduceerbaar | `latest` | commit `455f6c9` |

## 5. Bronnen en toelichting

| Bron | Waarvoor gebruikt |
| --- | --- |
| Opdrachtbeschrijving hoofdstuk 11 | eisen, structuur, tests, evaluatie |
| Debian-installatie en `interfaces(5)` | statische netwerkconfiguratie |
| Docker-documentatie (apt-repository voor Debian) | installatie van Docker Engine en Compose |
| README van de Jellyfin-SSO-plugin (K0lin-fork, 5.1.1) | opties, beperkingen (geen logout-callback, enkel webinterface en Quick Connect), gearchiveerd origineel project (R19) |
| Tailscale-documentatie (policy, tags, Split DNS) ⏳ | policysyntax, grants en tests; **bevestigen welke pagina's ik echt gebruikt heb** |
| Traefik-documentatie (file provider, forwardAuth, headers) ⏳ | idem |
| Authentik-documentatie (proxy provider, outpost, enrollment, bindings) ⏳ | idem |
| Jellyfin-documentatie ⏳ | idem |
| AI-assistent (Claude) | hulp bij planning, commando's, concepten van documentatie. Uitvoer zelf gecontroleerd; foute voorstellen gecorrigeerd (zie §6). ⏳ aanpassen aan wat de VIVES-regels over AI-gebruik vragen |

## 6. Gecorrigeerde AI-voorstellen

Omdat de AI-assistent soms zelfverzekerd fout zat, noteer ik de gevallen waarin ik het voorstel tegen de opdracht of de echte uitvoer heb gecontroleerd en aangepast:

- De aanname dat de Proxmox-host door de docent beheerd wordt (niet juist: mijn eigen geneste Proxmox).
- Een verkeerd aantal stromen in de kop van de zonematrix (25 in plaats van 26).
- Het advies om de ISO te verwijderen terwijl de eis al gehaald was.
- Een conceptmatrix die beweerde dat een testidentiteit niet in `pp-map-viewers` zat; Authentik toonde het tegendeel.
- Een tijdstempelinterpretatie in het incidentconcept: de logs staan in UTC (Brussel is UTC+1 in december); gecorrigeerd en consistent met het testlog van `JEL-01` om 20:39 lokaal.
- Een DNS-hypothese in het incidentrapport die door de commitgeschiedenis (`extra_hosts` in `428dcee`, vóór de fouten) werd uitgesloten als oorzaak.
- Een reconstructie van `routes.yml` die niet met het echte bestand overeenkwam (CRLF); in plaats daarvan werd het echte bestand aangepast en met hashes vergeleken.

## 7. Wat ik achteraf anders of beter zou doen

- **Tests per laag uitvoeren in plaats van gebundeld.** Veel `PASS`-resultaten staan op 07 en 08-12; dat werkte, maar liet weinig ruimte voor herhaling. Per laag testen had fouten eerder zichtbaar gemaakt.
- **Elke mijlpaal taggen.** Ik heb geen tags bijgehouden; de commitgeschiedenis vertelt het verhaal, maar een tag per mijlpaal had de chronologie rechtstreeks leesbaar gemaakt.
- **`.gitattributes` vanaf dag één voor alle tekstbestanden** (`*.yml`, `*.conf`, `*.md` met LF): CRLF veroorzaakte volledige diffs en een `routes.yml` waarop `sed` niets deed.
- **Eén logboekentry per sessie in één formaat.** In het logboek staan enkele entries dubbel (bv. de `arping`-controle), met een licht verschillende datumopmaak; ik heb ze niet samengevoegd om de geschiedenis niet te vervalsen.
- **De Proxmox-host eerder behandelen** (F21b): de bevinding dat poorten 22 en 8006 vanaf het lab bereikbaar zijn, kwam pas bij `SEC-01`. Een noodpad en een beslissing hadden vroeger moeten liggen.
- **Besluitnotities in het moment schrijven.** `0001` en `0002` hebben dezelfde titel in de bestandsnaam (`vm-installatie-vanaf-iso`) terwijl `0002` over statische DNS gaat. Dat heb ik bewust laten staan; de inhoud en het nummer zijn correct. Besluiten `0005`–`0008` zijn pas achteraf geschreven op basis van wat in runbook, logboek en tests staat.
- **Productie-aanpassingen** staan in `docs/testing/risk-register.md` §2 (VLAN's of apart beheernetwerk, TLS met interne CA, HA en back-ups voor Authentik, centrale logging, rootless Docker).

## 8. Afsluiting: waarom verschillende beveiligingslagen?

> Waarom hebben de publieke uitnodigingspagina, Jellyfin, de groepsgebonden wereldkaart en Minecraft verschillende beveiligingslagen nodig, en hoe voorkomen jullie dat registratie, VPN-toegang, een reverse proxy of een geslaagde login onbedoeld te veel vertrouwen geeft?

### 8.1 Waarom verschillende lagen

De vier toegangspatronen verschillen in wie er mag komen, wat er achter zit en welk protocol ze spreken. Eén gedeelde maatregel zou voor de ene te streng en voor de andere te zwak zijn.

| Toegangspatroon | Wie mag erbij | Wat is het risico | Gekozen lagen | Bewijs |
| --- | --- | --- | --- | --- |
| Publieke uitnodigingspagina | iedereen met de URL | misbruik, enumeratie; achter de pagina mag niets gevoeligs hangen | geen login (bewust), statische pagina, backendpoort enkel vanaf `edge01`, registratie levert enkel een pending account op (uitnodiging tijdsgebonden en eenmalig) | `WEB-01`, `WEB-02`, `IAM-03`, `IAM-04`, `IAM-05` |
| Jellyfin | leden van `pp-media-users` | Jellyfin heeft eigen gebruikers; een geslaagde login mag geen toegang geven zonder groep | Tailscale-pad, Traefik, OIDC bij Authentik met groepsbinding, poort 8096 enkel vanaf `edge01` | `JEL-01`, `JEL-02`, `PRX-02`, `VPN-04` |
| Wereldkaart | leden van `pp-map-viewers` | de kaartbackend kent geen gebruikers en vertrouwt wat de proxy zegt | forward auth in Traefik met groepsbinding in Authentik; backend enkel bereikbaar vanaf `edge01`; headers niet vertrouwd | `MAP-01`, `MAP-02`, `MAP-03`, `IAM-02` |
| Minecraft | gewhitelistte spelers in `group:minecraft` | geen HTTP, dus geen proxy en geen Authentik; een speler zonder VPN mag de poort niet zien | Tailscale-groep (netwerklaag), whitelist en `online-mode` (applicatielaag), geen RCON, hostfirewall | `VPN-02`, `VPN-03`, `MC-01`, `MC-02` |

Daarnaast heeft de adminapp (forward auth, `pp-it-admins` en TOTP) en SSH (sleutel, `AllowUsers`, Tailscale-grant én nftables) een eigen laag. Een ontwerp waarin één punt alles beslist, gaat mis zodra die ene beslissing fout of onbereikbaar is.

### 8.2 Hoe voorkomen we onbedoeld te veel vertrouwen

Elke laag beantwoordt maar één vraag en geeft nooit door wat ze niet heeft vastgesteld:

1. **Registratie is geen autorisatie.** Een geldige uitnodiging maakt enkel een account in `pp-pending-players`; dat account krijgt nergens toegang (`IAM-05`). Goedkeuring is een aparte, bewuste stap die Authentik-groep, Tailscale-groep en whitelist apart wijzigt (`IAM-06`).
2. **VPN-toegang is geen applicatietoegang.** Een playtester bereikt de proxy, maar Authentik weigert Jellyfin (`VPN-04`); iemand buiten `group:minecraft` ziet `game01` niet eens (`VPN-03`). Omgekeerd is een Authentik-groep geen netwerkrecht: lidmaatschap van `pp-playtesters` geeft op zichzelf geen toegang (identity-access-matrix §5).
3. **Een reverse proxy is geen authenticatie.** Traefik stuurt door en beslist zelf niets; voor `admin` en `map` vraagt hij elke keer Authentik (forward auth). Valt Authentik uit, dan geeft Traefik na circa 30 s een `500` in plaats van inhoud (`FAIL-01`: fail closed). Zelf aangeleverde `X-authentik-*`-headers geven geen toegang (`IAM-02`, `MAP-03`), en de backends accepteren enkel verkeer van `edge01` (`PRX-03`, `WEB-02`).
4. **Een geslaagde login is geen toegang tot alles.** Authentik weigert een ingelogde gebruiker zonder de juiste groep (`MAP-02`, `JEL-02`); de weigering gebeurt vóór de backend. De autorisatie ligt in Authentik, niet in de Jellyfin-plugin die ik als minst betrouwbaar onderdeel beschouw (R19).
5. **Twee onafhankelijke handhavingspunten waar het kan.** Tailscale-policy én nftables per VM (runbook §15.4, metingen 9 en 10): een fout in één laag geeft niet automatisch toegang.
6. **Elke negatieve test heeft een positieve controle**, zodat een weigering aantoonbaar door de bedoelde maatregel komt en niet door een kapot pad.

### 8.3 Wat dit niet oplost (resterende risico's)

- De Proxmox-host (poorten 22 en 8006) is vanaf het lab bereikbaar (`SEC-01` `FAIL`, issue #1, R06/R09). Dit is een bewuste ontwerpkeuze (advies docent: de host niet wijzigen) met een open restrisico, geen opgelost punt.
- Geen TLS: sessiecookies, OIDC-codes en tokens gaan onversleuteld over het labnetwerk (R03, R20).
- Authentik is één enkel punt van uitval; nieuwe logins vallen weg (R02). Bestaande Jellyfin-sessies blijven werken tijdens de uitval, dus een in Authentik uitgeschakelde gebruiker behoudt zijn lopende Jellyfin-sessie tot die verloopt of in Jellyfin wordt ingetrokken (`FAIL-01`, afbakening).
- De lokale Jellyfin-beheerder omzeilt Authentik en MFA (R21 ⏳); het break-glassaccount is tijdens de uitval niet getest ⏳.
- Offboarden van een Minecraft-speler is handwerk op `whitelist.json` (`MC_WHITELIST` verwijdert niets).
- Alle lagen worden door één beheerder beheerd, zonder vier-ogenprincipe (R08).
