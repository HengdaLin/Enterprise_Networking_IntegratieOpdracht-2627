# Acceptatietests

**Laatst bijgewerkt:** 08-12-2026 
**Status:** testmatrix opgesteld (28 verplichte tests uit de opdracht, §7). 
27 tests zijn uitgevoerd met `PASS` (`MGT-01`, `VPN-01`, `VPN-02`, `VPN-03`, `VPN-04`, `DNS-01`, `PRX-01`, `PRX-02`, `PRX-03`, `WEB-01`, `WEB-02`, `JEL-01`, `JEL-02`, `IAM-01`, `IAM-02`, `IAM-03`, `IAM-04`, `IAM-05`, `IAM-06`, `MAP-01`, `MAP-02`, `MAP-03`, `MC-01`, `MC-02`, `SEC-02`, `FAIL-01`, `PVE-01`). `SEC-01` is uitgevoerd met status `FAIL` (Proxmox-host vanaf het lab bereikbaar, issue #1). Geen enkele test staat nog op `BLOCKED`. Een status wordt pas `PASS` of `FAIL` met ingevulde uitvoering en bewijs.




## 1. Werkwijze

- Elke test heeft een eigen uitvoeringsblok in §4 met: datum en uitvoerder, precondities en identiteit, concrete actie, verwacht resultaat, werkelijk resultaat, status, bewijs en issue-verwijzing.
- Statussen: `PASS`, `FAIL` of `BLOCKED` (opdracht §7). `BLOCKED` betekent hier: de test is nog niet uitgevoerd omdat hij nog niet is uitgevoerd (de kolom *Blokkade* zegt waarom).
- Bewijs is beknopt en geredigeerd: relevante regel(s) uit een commando-uitvoer of log, met context. Een screenshot zonder context telt niet. Geen secrets, tokens, uitnodigingslinks of ongeredigeerde publieke IP's.
- Negatieve tests worden even zorgvuldig uitgevoerd als positieve: bij elke negatieve test hoort ook een positieve controle dat het pad zonder de blokkade wél werkt (anders bewijst een mislukte verbinding niets).
- Bij `FAIL`: issue aanmaken en hier verwijzen.
- Poorten (8080, 8081, 8082, 8096, 9000) komen uit docs/network/zones-access-matrix.md en zijn bevestigd in de Compose-bestanden (zie PRX-03).

## 2. Overzicht

| ID | Type | Minimale test (opdracht §7) | Matrixregels | Status | Blokkade |
| --- | --- | --- | --- | --- | --- |
| `PVE-01` | resource | de drie VM's blijven samen binnen CPU-, RAM- en diskbudget | n.v.t. | `PASS` | uitgevoerd 08-12-2026, zie §4 |
| `SEC-01` | negatief | Guest bereikt geen interne of managementzone | F21, F21b | `FAIL` | uitgevoerd 08-12-2026, zie §4; issue #1 (Proxmox-host vanaf het lab bereikbaar) |
| `SEC-02` | negatief | Staff of playtester kan geen beheerinterface bereiken | F21b, F22 | `PASS` | uitgevoerd 08-12-2026, zie §4 |
| `MGT-01` | positief | een IT-beheerder bereikt de bedoelde VM via SSH | F23 | `PASS` | uitgevoerd 06-12-2026, zie §4 |
| `VPN-01` | positief | media-user bereikt Jellyfin extern via Traefik over Tailscale en moet nog altijd via Authentik | F04 | `PASS` | n.v.t. (zie §4) |
| `VPN-02` | positief | playtester bereikt de Tailscale-node van `game01` op TCP/25565 | F17 | `PASS` | n.v.t. (zie §4); join met Minecraft-client via Tailscale onder `MC-01` |
| `VPN-03` | negatief | media-only gebruiker bereikt Minecraft niet | F19 | `PASS` | n.v.t. (zie §4); testidentiteit is een gewone tailnetgebruiker, aparte media-only-identiteit volgt met Authentik ⏳ |
| `VPN-04` | gelaagd | playtester bereikt de proxy, maar Authentik weigert Jellyfin; SSH weigert zonder geldig account en sleutel | F07, F22 | `PASS` | n.v.t. (zie §4); SSH met tweede sleutel uitgevoerd onder `SEC-02` |
| `DNS-01` | positief | Jellyfin, wereldkaart en Minecraft worden via Split DNS correct opgelost | F24 | `PASS` | uitgevoerd 06-12-2026, zie §4 |
| `PRX-01` | positief | Traefik routeert Jellyfin, Authentik, admin, uitnodiging en wereldkaart correct | F04, F05, F08 | `PASS` | n.v.t. (zie §4) |
| `PRX-02` | negatief | Jellyfin-poort `8096` is niet rechtstreeks bereikbaar voor eindgebruikers | F06 | `PASS` | uitgevoerd 06-12-2026, zie §4 |
| `PRX-03` | negatief | database-, uitnodigings- en kaartbackendpoorten en het Traefik-dashboard zijn niet breed bereikbaar | F09, F10, F12 | `PASS` | n.v.t. (zie §4) |
| `WEB-01` | positief | de uitnodigingspagina is zonder login bereikbaar vanaf de afgesproken lokale labzijde en via Tailscale | F01 | `PASS` | uitgevoerd 07-12-2026, zie §4; test met een gewone tailnetgebruiker op het testlaptop ⏳ |
| `WEB-02` | segmentatie | de uitnodigingspagina draait op `media01` en alleen `edge01` bereikt haar backendpoort | F02 | `PASS` | uitgevoerd 07-12-2026, zie §4 |
| `JEL-01` | positief | toegelaten gebruiker meldt aan via OIDC en speelt een testbestand af | F04, F25 | `PASS` | n.v.t. (zie §4); Tailscale-pad onder `VPN-01`  |
| `JEL-02` | negatief | playtester zonder mediagroep krijgt geen Jellyfin-toegang | F07 | `PASS` | n.v.t. (zie §4) |
| `IAM-01` | MFA | adminapp vereist IT-groep en TOTP | F08, F11, F12 | `PASS` | n.v.t. (zie §4) |
| `IAM-02` | negatief | zelf aangeleverde identity-header omzeilt forward auth niet | F13 | `PASS` | n.v.t. (zie §4) |
| `IAM-03` | enrollment | een geldige, tijdsgebonden uitnodiging maakt een account in `pp-pending-players` | F03 | `PASS` | n.v.t. (zie §4) |
| `IAM-04` | negatief | een ongeldige, verlopen of hergebruikte uitnodiging wordt geweigerd | F03 | `PASS` | n.v.t. (zie §4) |
| `IAM-05` | least privilege | een pending account krijgt geen Jellyfin-, kaart-, Minecraft- of beheerrechten | n.v.t. (aanvullende regel) | `PASS` | n.v.t. (zie §4) |
| `IAM-06` | lifecycle | goedkeuring en offboarding wijzigen alleen de bedoelde groeps-, VPN- en whitelistrechten | n.v.t. | `PASS` | n.v.t. (zie §4); zie `docs/access/enrollment-lifecycle.md` |
| `MAP-01` | positief | een lid van `pp-map-viewers` kan via Traefik de gegenereerde kaart op `game01` bekijken | F14 | `PASS` | n.v.t. (zie §4); Tailscale-pad onder `VPN-01` |
| `MAP-02` | negatief | een aangemelde gebruiker zonder `pp-map-viewers` wordt geweigerd | F16 | `PASS` | n.v.t. (zie §4) |
| `MAP-03` | segmentatie | de kaartbackend op `game01` is niet rechtstreeks bereikbaar en vertrouwt geen aangeleverde identity-header | F13, F15 | `PASS` | n.v.t. (zie §4) |
| `FAIL-01` | uitval | nieuwe Jellyfin-login, adminapp en wereldkaart reageren veilig bij IdP/outpost-uitval; de publieke uitnodigingspagina blijft statisch bereikbaar | F01, F25 | `PASS` | uitgevoerd 08-12-2026, zie §4 |
| `MC-01` | positief | toegelaten en gewhiteliste playtester kan de Minecraft-server joinen | F17, F18 | `PASS` | n.v.t. (zie §4) |
| `MC-02` | negatief | niet-toegelaten externe gebruiker bereikt Minecraft niet via Tailscale en RCON is niet bereikbaar | F19, F20 | `PASS` | n.v.t. (zie §4) |

Tellers: 28 tests, 27 `PASS`, 1 `FAIL`, 0 `BLOCKED`.




## 3. Geplande aanpak per test

Dit is het oorspronkelijke plan; de uitvoering staat in §4. Commando's en URL's worden bij uitvoering vervangen door wat echt gebruikt is.

| ID | Identiteit en precondities | Geplande actie | Verwacht resultaat |
| --- | --- | --- | --- |
| `PVE-01` | host: root; drie VM's actief met Jellyfin-testbestand, Minecraft met spelers en een Authentik-login | op de host `free -h`, `swapon --show`, `zpool list` en Proxmox-Summary tijdens elk scenario; scenario's in `resource-budget.md` §5 | host-RAM en CPU binnen budget, geen swap, ≥ 15 GB vrij |
| `SEC-01` | Guest: toestel op het labnetwerk zonder account of sleutel | vanaf dat toestel proberen: TCP 22 naar de VM's, 8006 naar `10.20.27.9`, backendpoorten 5432/8080/8081/8082/8096/9000 | VM-poorten en backends geweigerd; 8006 volgens besluit F21b (⏳, mogelijk beperkt door het restrisico) |
| `SEC-02` | Staff (`media-user`) en playtester, elk eigen apparaat of identiteit | proberen SSH, Traefik-dashboard, Authentik-beheer en Proxmox te bereiken, via lab en via Tailscale | geweigerd door `TS`, `FW`, `SSH` of `AK`; Proxmox volgens F21b |
| `MGT-01` | `it-admin` met eigen SSH-sleutel | `ssh` naar `edge01`, `media01` en `game01` met sleutel; `sudo -l` | login lukt met sleutel, wachtwoordlogin uit |
| `VPN-01` | `media-user` verbonden met Tailscale | `jellyfin.pixelpeak.test` openen via Tailscale | resolutie via Split DNS, Traefik bereikt, Authentik-login vereist, daarna Jellyfin |
| `VPN-02` | playtester in de Tailscale Minecraft-groep | TCP-connectie naar de Tailscale-node van `game01`, poort 25565 | verbinding mogelijk |
| `VPN-03` | media-only gebruiker, niet in de Minecraft-groep | zelfde connectie naar `game01:25565` via Tailscale | verbinding geweigerd of time-out |
| `VPN-04` | playtester zonder mediagroep | (a) Jellyfin-URL openen; (b) SSH naar een VM zonder sleutel en account | (a) proxy bereikt, Authentik weigert; (b) SSH weigert |
| `DNS-01` | client op lab en via Tailscale | `dig`/`nslookup` voor Jellyfin, kaart en Minecraft-naam | juiste adressen per Split DNS |
| `PRX-01` | `it-admin`, `media-user`, `map-viewer`, kandidaat | elke route via Traefik openen (Jellyfin, Authentik, admin, join, map) | elke host landt op de bedoelde backend |
| `PRX-02` | eindgebruiker op lab en Tailscale | `curl` naar `media01:8096` | geweigerd |
| `PRX-03` | client vanaf het lab en `edge01`/`game01` als bron | poortscan of `curl`/`nc` op 5432, 8081, 8082 en dashboardpoort | niet bereikbaar behalve vanaf `edge01` waar bedoeld; dashboard niet breed |
| `WEB-01` | geen login, lab-client en Tailscale-client | `join.pixelpeak.test` openen | pagina zichtbaar zonder login, beide paden |
| `WEB-02` | `docker ps` op `media01`; bronnen `edge01` en een andere host | `ss -tlnp` op `media01` en `curl` naar `media01:8081` vanaf `edge01` en vanaf andere bron | enkel `edge01` bereikt 8081 |
| `JEL-01` | gebruiker in `pp-media-users` | OIDC-login en afspelen van één testbestand | login via Authentik, bestand speelt af (zonder zware transcoding) |
| `JEL-02` | playtester zonder `pp-media-users` | Jellyfin openen en inloggen proberen | geweigerd |
| `IAM-01` | `it-admin` met TOTP; gebruiker zonder IT-groep | `admin.pixelpeak.test` openen | IT-groep en TOTP vereist; anderen geweigerd |
| `IAM-02` | zonder login | `curl -H "X-Authentik-Username: admin"` naar de adminapp via Traefik | geweigerd of header genegeerd; adminapp toont geen identiteit |
| `IAM-03` | geldige, nog niet gebruikte uitnodiging | registreren via de uitnodiging | account bestaat in `pp-pending-players` en nergens anders |
| `IAM-04` | ongeldige, verlopen en hergebruikte uitnodiging | elk van de drie proberen | alle drie geweigerd |
| `IAM-05` | pending account | Jellyfin, kaart, Minecraft en beheer proberen | alles geweigerd |
| `IAM-06` | testaccount | goedkeuren, daarna offboarden; groepen, Tailscale-groep en whitelist vergelijken vóór en na | enkel de bedoelde rechten veranderen |
| `MAP-01` | `pp-mapviewer` (lid van `pp-map-viewers`), nieuwe sessie | `map.pixelpeak.test` openen en aanmelden | gegenereerde kaart zichtbaar |
| `MAP-02` | aangemelde gebruiker zonder `pp-map-viewers` | zelfde URL openen | Authentik weigert, backend niet bereikt |
| `MAP-03` | geen login; bronnen werkstation, `media01` en `edge01` | `curl` naar `game01:8082`; `curl` via Traefik met gespoofde `X-authentik-*`-headers | enkel `edge01` bereikt de backend; headers geven geen toegang |
| `FAIL-01` | Authentik/outpost gestopt (`docker stop`) | nieuwe Jellyfin-login, adminapp, kaart en join-pagina proberen | login, admin en kaart weigeren veilig; join-pagina blijft bereikbaar |
| `MC-01` | gewhiteliste playtester in de Minecraft-groep | joinen op Minecraft | join lukt |
| `MC-02` | niet-toegelaten externe gebruiker; poort 25575 | joinen via Tailscale; `nc` naar RCON | beide geweigerd |

## 4. Uitvoeringen

Eén blok per test. Kopieer het sjabloon, vul het in na uitvoering en pas de status in §2 aan.

### Sjabloon

| Veld | Waarde |
| --- | --- |
| Test-ID | |
| Datum en uitvoerder | |
| Precondities en identiteit | |
| Concrete actie | |
| Verwacht resultaat | |
| Werkelijk resultaat | |
| Status | `PASS` / `FAIL` / `BLOCKED` |
| Bewijs (beknopt, geredigeerd) | |
| Issue bij afwijking | |

### Uitgevoerde tests

#### MGT-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `MGT-01` |
| Datum en uitvoerder | 06-12-2026, 17:18, Hengda Lin |
| Precondities en identiteit | rol `it-admin`: gebruiker `hengda` met eigen SSH-sleutel op het werkstation; SSH-hardening actief op alle drie de VM's (drop-in `10-hardening.conf`, `PasswordAuthentication no`, `AllowUsers hengda`); toegang via het labadres (niet via Tailscale) |
| Concrete actie | per VM `ssh -o PreferredAuthentications=publickey -o PasswordAuthentication=no hengda@<ip> "hostname; id -un; sudo -n true; date"` voor `10.20.27.181`, `.182` en `.183` |
| Verwacht resultaat | login lukt met sleutel op de bedoelde VM; `sudo` vraagt een wachtwoord |
| Werkelijk resultaat | `edge01`, `media01` en `game01` antwoorden met de juiste hostname en gebruiker `hengda`; `sudo: a password is required` |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | uitvoer per VM: `edge01 / hengda / sudo: a password is required / 2026-12-06 17:18:25`, idem `media01` (17:18:26) en `game01` (17:18:27); eerder `Authenticated … using "publickey"` (runbook §10) |
| Issue bij afwijking | n.v.t. |

Afbakening: dit bewijst de positieve kant van het beheerpad vanaf het labadres. De negatieve kant (wachtwoordlogin en root geweigerd) staat in het runbook §10; die vult later `VPN-04` en `SEC-02` aan, samen met de test via Tailscale en met een tweede identiteit (⏳).

#### VPN-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `VPN-01` |
| Datum en uitvoerder | 07-12-2026, ±21:18 tot 21:25, Hengda Lin |
| Precondities en identiteit | gewone tailnetgebruiker (Member, geen admin) op een apart testtoestel buiten het labnetwerk (Wi-Fi), bediend via TeamViewer; Authentik-gebruiker `pp-mediauser` (lid van `pp-media-users`); Split DNS en grant `autogroup:member` naar `tag:edge` op TCP 80 actief |
| Concrete actie | `tailscale status`, `Resolve-DnsName jellyfin.pixelpeak.test`, `Test-NetConnection` naar `100.99.30.35:80`, `10.20.27.181:80` en `100.96.132.20:8096`; daarna in een privévenster `http://jellyfin.pixelpeak.test` geopend, "Sign in with SSO" gekozen, aangemeld bij Authentik als `pp-mediauser` en `pixelpeak-test` afgespeeld |
| Verwacht resultaat | naam lost op naar het Tailscale-adres van `edge01`; poort 80 bereikbaar via Tailscale; labadres en `media01:8096` niet bereikbaar; login loopt via Authentik; Jellyfin speelt het testbestand af |
| Werkelijk resultaat | peers: enkel `edge01` en `game01`, `media01` onzichtbaar; `jellyfin.pixelpeak.test` geeft `100.99.30.35`; `100.99.30.35:80` `True` via interface Tailscale; `10.20.27.181:80` `False` via Wi-Fi; `100.96.132.20:8096` `False`; login via Authentik als `pp-mediauser` en afspelen met beeld en geluid |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Tailscale_VPN-01_PAD.png` (metingen, bijgesneden), `Jellyfin_pp-mediauser_VPN_ALLOWED.png` (afspelend bestand) en `Jellyfin_pp-mediauser_VPN_IDENTITY.png` (profiel); publiek adres, accountnaam en toestelnaam bewust geredigeerd |
| Issue bij afwijking | n.v.t. |

Afbakening: de Jellyfin-loginpagina zelf is zonder Authentik te openen, omdat de route bewust geen forward auth heeft; toegang tot de inhoud vereist een Authentik-login via de SSO-plugin (`JEL-01`, `JEL-02`). De lokale login blijft bestaan als noodtoegang (risicoregister R21). Het labpad voor deze identiteit is niet getest, want het toestel stond buiten het labnetwerk.

#### VPN-02

| Veld | Waarde |
| --- | --- |
| Test-ID | `VPN-02` |
| Datum en uitvoerder | 06-12-2026, ±21:10, Hengda Lin |
| Precondities en identiteit | rol `playtester`: tweede account (Member, geen admin) op een apart testtoestel, lid van `group:minecraft`; `game01` met `tag:game` (`100.85.34.87`); Minecraft-container `healthy`, poort 25565 gepubliceerd op het Tailscale-adres |
| Concrete actie | op het testtoestel: `tailscale ping 100.85.34.87` en `Test-NetConnection 100.85.34.87 -Port 25565` |
| Verwacht resultaat | verbinding naar TCP 25565 mogelijk |
| Werkelijk resultaat | `pong from game01 (100.85.34.87)` (eerst via DERP, daarna direct); `TcpTestSucceeded: True`; `tailscale status` toont enkel `game01` (`tagged-devices`) als peer |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `100.85.34.87  25565  True`; in dezelfde sessie `100.85.34.87  22  False` (SSH blijft dicht voor de playtester) |
| Issue bij afwijking | n.v.t. |

Afbakening: dit bewijst het netwerkpad op TCP-niveau. De echte join met een Minecraft-client via Tailscale en de whitelist-controle staan onder `MC-01`.

#### VPN-03

| Veld | Waarde |
| --- | --- |
| Test-ID | `VPN-03` |
| Datum en uitvoerder | 06-12-2026, 21:07 en 21:15, Hengda Lin |
| Precondities en identiteit | zelfde testidentiteit, **niet** in `group:minecraft` (enkel `autogroup:member`): eerst vóór het toevoegen aan de groep, daarna na het verwijderen uit de groep |
| Concrete actie | `Test-NetConnection 100.85.34.87 -Port 25565` en `tailscale status` op het testtoestel |
| Verwacht resultaat | verbinding geweigerd of time-out; `game01` niet zichtbaar |
| Werkelijk resultaat | beide keren `TcpTestSucceeded: False`; `tailscale status` toont geen enkele peer |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `100.85.34.87  25565  False` (vóór en na); positieve controle: tussen die twee momenten, in de groep, `True` (zie `VPN-02`) |
| Issue bij afwijking | n.v.t. |

Afbakening: de testidentiteit is een gewone tailnetgebruiker (opdracht §6.4). Een aparte media-only-gebruiker in Authentik volgt later (⏳). Dit bewijst ook het intrekken: na het verwijderen uit de groep verdwijnt de toegang meteen (voorbereiding op `IAM-06`).

#### VPN-04

| Veld | Waarde |
| --- | --- |
| Test-ID | `VPN-04` |
| Datum en uitvoerder | 07-12-2026, ±21:30 tot 21:34, Hengda Lin |
| Precondities en identiteit | rol `playtester`: gewone tailnetgebruiker (Member, geen admin) in `group:minecraft` op een testtoestel buiten het labnetwerk; Authentik-gebruiker `pp-playtester`, geen lid van `pp-media-users`; positieve controle: `VPN-01` en `JEL-01` (een lid van de mediagroep komt wel binnen) |
| Concrete actie | `Test-NetConnection` naar `100.99.30.35` op poort 80 en 22 en naar `100.85.34.87` op poort 22; daarna in een privévenster `http://jellyfin.pixelpeak.test` geopend, "Sign in with SSO" gekozen en aangemeld als `pp-playtester` |
| Verwacht resultaat | proxy bereikbaar; Authentik weigert Jellyfin; SSH niet bereikbaar |
| Werkelijk resultaat | `edge01:80` `True` via interface Tailscale; `edge01:22` en `game01:22` `False`; Authentik toont "Permission denied" voor `pp-playtester`, er is geen Jellyfin-sessie |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Tailscale_VPN-04_PAD.png` (metingen, adressen deels afgedekt) en `Jellyfin_pp-playtester_VPN_DENIED.png` (Authentik-weigering, bijgesneden) |
| Issue bij afwijking | n.v.t. |

Afbakening: het SSH-deel bewijst dat poort 22 voor deze identiteit niet bereikbaar is, door de Tailscale-policy (geen grant op poort 22) en de hostfirewall (`tailscale0` laat SSH enkel toe vanaf het beheeradres). De weigering van wachtwoordlogin en root-login (geen geldig account of sleutel) staat in het runbook §10 en is getest via het labadres; een echte SSH-poging met een tweede, niet-geautoriseerde sleutel is uitgevoerd onder `SEC-02` (via het labadres).

#### DNS-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `DNS-01` |
| Datum en uitvoerder | 06-12-2026, ±21:48 tot 21:55, Hengda Lin |
| Precondities en identiteit | twee views van `pixelpeak.test` op `edge01` (CoreDNS): labview op `10.20.27.181`, Tailscale-view op `100.99.30.35`; Tailscale Split DNS voor `pixelpeak.test` naar `100.99.30.35`; grant `autogroup:member` naar `tag:edge` op TCP/UDP 53. Identiteiten: gewone tailnetgebruiker (Gmail, Member) op het testtoestel en beheerder (Owner) op het werkstation; labview vanaf het werkstation met expliciete server |
| Concrete actie | `Resolve-DnsName` en `nslookup` voor `minecraft`, `jellyfin` en `map` onder `pixelpeak.test`; controle op `www.vives.be` en op een onbestaande naam |
| Verwacht resultaat | labview: Jellyfin en kaart `10.20.27.181`, Minecraft `10.20.27.183`; Tailscale-view: Jellyfin en kaart `100.99.30.35`, Minecraft `100.85.34.87`; gewone internetnamen blijven oplossen; onbekende namen mislukken |
| Werkelijk resultaat | labview en Tailscale-view geven de verwachte adressen, op beide identiteiten; `www.vives.be` lost op; `bestaatniet.pixelpeak.test` geeft `RCODE_SERVER_FAILURE`; `google.com` bij de interne DNS-server geeft `Query refused` (geen open resolver) |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `minecraft.pixelpeak.test A 100.85.34.87`, `jellyfin.pixelpeak.test A 100.99.30.35` (Tailscale-view); `minecraft` `10.20.27.183`, `jellyfin` `10.20.27.181` (labview) |
| Issue bij afwijking | n.v.t. Bevinding: onbekende namen geven SERVFAIL in plaats van NXDOMAIN (gedrag van de `hosts`-plugin zonder fallthrough); geen functioneel effect |

Afbakening: dit bewijst naamresolutie, niet de bereikbaarheid van Jellyfin of de kaart. Die hangen af van Traefik en de backends (`PRX-01`).

#### PRX-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `PRX-01` |
| Datum en uitvoerder | 07-12-2026 ±23:55 tot 08-12-2026 00:02, Hengda Lin |
| Precondities en identiteit | Traefik op `edge01` met bestandsprovider; routes voor `jellyfin`, `auth`, `admin`, `join` en `map` onder `pixelpeak.test`; geen login; werkstation op het lab, `edge01` aangesproken via `--resolve` op `10.20.27.181`. |
| Concrete actie | `curl.exe` met `--resolve` naar elke host en toon statuscode en hostnaam van een eventuele doorverwijzing: `jellyfin` (`/System/Info/Public`), `auth` (`/-/health/live/`), `admin`, `join`, `map` en een onbestaande host als negatieve controle. Daarna op `edge01`, `media01` en `game01` een inhoudscontrole op `jellyfin` (`ProductName`) en `join` (`<h1>`). |
| Verwacht resultaat | `jellyfin`, `auth` en `join` antwoorden zelf (`200`); `admin` en `map` sturen door naar `auth.pixelpeak.test` (forward auth); een onbekende host geeft `404`. |
| Werkelijk resultaat | `jellyfin` `200`, `auth` `200`, `admin` `302 → auth.pixelpeak.test`, `join` `200`, `map` `302 → auth.pixelpeak.test`, `nietbestaand` `404`. Inhoudscontrole via `edge01`, `media01` en `game01`: `jellyfin` levert `ProductName` `Jellyfin Server` en `join` bevat `<h1>Word PixelPeak-playtester</h1>` (`1` treffer), telkens met hetzelfde resultaat. |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `jellyfin.pixelpeak.test/System/Info/Public 200`, `auth.pixelpeak.test/-/health/live/ 200`, `admin.pixelpeak.test/ 302 -> auth.pixelpeak.test`, `join.pixelpeak.test/ 200`, `map.pixelpeak.test/ 302 -> auth.pixelpeak.test`, `nietbestaand.pixelpeak.test/ 404`; `ProductName: Jellyfin Server` en `grep -c '<h1>Word PixelPeak-playtester</h1>' → 1` vanaf drie VM's. Dat `admin` en `map` op de bedoelde backend landen, blijkt uit de ingelogde bewijzen: `IAM-01` (adminapp met `pp-itadmin`) en `MAP-01` (wereldkaart). |
| Issue bij afwijking | n.v.t. |

Afbakening: de statuscodes van `admin` en `map` onderscheiden die twee routes niet van elkaar; dat doen de ingelogde bewijzen in `IAM-01` en `MAP-01`. Getest via het labpad; het Tailscale-pad is voor `join` (`WEB-01`) en `jellyfin` (`VPN-01`) bewezen, niet opnieuw voor alle hosts. De drie VM's bereiken Traefik op poort 80 van `edge01` via het labadres.

**Aanvulling (08-12-2026, ±02:25, Hengda Lin): security headers.** Na het toevoegen van de middleware `secure-headers` aan de routers `join`, `admin` en `map` is met `curl.exe -I --resolve …:80:10.20.27.181` per host gecontroleerd: `join` `200`, `admin` `302` en `map` `302` (statuscodes ongewijzigd) en alle drie tonen `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin` en `Permissions-Policy: camera=(), microphone=(), geolocation=()`. `jellyfin` (`302`) toont geen van die headers van Traefik; `auth` (`302`) toont enkel `Referrer-Policy`, `X-Content-Type-Options` en `X-Frame-Options`, die Authentik zelf meestuurt (zonder `Permissions-Policy`). Geen `Content-Security-Policy` ⏳. Bewijs: uitvoer van de header-test (niet als afbeelding bewaard).

#### PRX-02

| Veld | Waarde |
| --- | --- |
| Test-ID | `PRX-02` |
| Datum en uitvoerder | 06-12-2026, ±22:35 tot 22:45, Hengda Lin |
| Precondities en identiteit | Jellyfin 12.4.0 draait op `media01` (`pp-jellyfin`, `healthy`), gepubliceerd op `10.20.27.182:8096`; werkstation van de beheerder op het lab (`10.21.2.100`, dus geen proxy) als "eindgebruiker"; `edge01` (`10.20.27.181`) als enige toegestane bron |
| Concrete actie | `Invoke-WebRequest http://10.20.27.182:8096/health -TimeoutSec 5` op het werkstation, vóór en na het activeren van de `forward`-regel; `curl http://10.20.27.182:8096/health` op `edge01`; nieuwe SSH-sessie naar `media01` |
| Verwacht resultaat | vóór: poort bereikbaar vanaf het werkstation; na: werkstation geweigerd (time-out), `edge01` bereikt de poort, SSH-beheer blijft werken |
| Werkelijk resultaat | vóór: `200 Healthy` vanaf het werkstation; na: `The operation has timed out` vanaf het werkstation, `Healthy` vanaf `edge01`, SSH naar `media01` werkt |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `nft list chain inet pixelpeak forward` toont twee regels: log (5/min) en `drop` voor `ct original` bestemming `10.20.27.182:8096` met `ip saddr != 10.20.27.181` |
| Issue bij afwijking | n.v.t. Eerste poging (zonder `ct direction original`) blokkeerde ook `edge01`, omdat de regel de antwoordpakketten (bron: container) trof; opgelost en opnieuw getest |

Afbakening: dit bewijst de weigering vanaf het labnetwerk en de toegang voor `edge01`. Tailscale-pad: op het testtoestel (gewone tailnetgebruiker) geeft `Test-NetConnection 100.96.132.20 -Port 8096` `TcpTestSucceeded: False`; het pakket vertrekt via het Wi-Fi-interface omdat `media01` voor die identiteit niet zichtbaar is (geen grant naar `tag:media`).

#### PRX-03

| Veld | Waarde |
| --- | --- |
| Test-ID | `PRX-03` |
| Datum en uitvoerder | 07-12-2026, ±23:45 tot 23:53, Hengda Lin |
| Precondities en identiteit | `forward`-regels op `media01` voor 8080, 8081, 8096 en 9000 en op `game01` voor 8082, telkens enkel bron `edge01`; PostgreSQL zonder gepubliceerde poort; Traefik met `--api.dashboard=false` en `--api.insecure=false`, enkel poort 80 gepubliceerd. Bronnen: werkstation (lab, `10.21.2.100`), `game01` en `edge01` (de enige toegestane bron). |
| Concrete actie | A) vanaf het werkstation `Test-NetConnection` naar `10.20.27.182` op 5432, 8080, 8081, 8096, 9000, naar `10.20.27.183:8082` en `10.20.27.181:8080`, en `curl.exe` naar `/dashboard/` en `/api/rawdata` op `10.20.27.181`. B) vanaf `edge01` dezelfde poorten van `media01` en `game01:8082` met `/dev/tcp`. C) vanaf `game01` de poorten van `media01`. D) `ss -tlnp` op `media01`. |
| Verwacht resultaat | A en C: alles geweigerd; dashboard en API niet bereikbaar. B: enkel `edge01` bereikt 8080, 8081, 8096, 9000 en `game01:8082`; 5432 bereikt niemand. D: 5432 luistert niet op het VM-adres. |
| Werkelijk resultaat | A: alle zeven poorten `False`; `/dashboard/` en `/api/rawdata` geven `404`. B: `8080`, `8081`, `8096`, `9000` en `game01:8082` `OPEN`, `5432` `DICHT`. C: alle vijf `DICHT`. D: vier luisterpoorten op `10.20.27.182`, geen regel voor 5432. |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `media01:5432 False`, `media01:8080 False`, `media01:8081 False`, `media01:8096 False`, `media01:9000 False`, `game01:8082 False`, `edge01:8080 False`, `dashboard: 404`, `api: 404` (werkstation); `media01:8080 OPEN`, `8081 OPEN`, `8096 OPEN`, `9000 OPEN`, `5432 DICHT`, `game01:8082 OPEN` (`edge01`); alle `DICHT` (`game01`); `ss`: `10.20.27.182:9000`, `:8080`, `:8081`, `:8096`. |
| Issue bij afwijking | n.v.t. |

Afbakening: getest vanuit het labnetwerk en vanaf de interne VM's. Het Tailscale-pad is hier niet apart gemeten: `media01` is voor een gewone tailnetgebruiker niet zichtbaar (`VPN-01`) en voor `game01` bestaat enkel een grant op poort 25565 voor `group:minecraft` (`VPN-02`). De `404` voor het dashboard bewijst dat Traefik er geen route voor heeft; dat de dashboardfunctie uit staat blijkt uit de compose (`--api.dashboard=false`, `--api.insecure=false`).



#### MC-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `MC-01` |
| Datum en uitvoerder | 07-12-2026, ±23:00–23:15, Hengda Lin |
| Precondities en identiteit | Testaccount (tweede tailnetaccount) in `group:minecraft`, aangemeld op de testlaptop buiten het labnetwerk. Eén gewhiteliste speler in `whitelist.json`. Minecraft Java-client en server op versie 26.3, `ONLINE_MODE` aan. |
| Concrete actie | 1) `tailscale status` en `Test-NetConnection 100.85.34.87 -Port 25565` op de laptop. 2) Joinen op `100.85.34.87:25565` met de gewhitelist speler. 3) Op `game01` het aantal joinregels tellen en het bronadres van de verbinding uit de log halen, zonder spelersnaam. 4) Vanaf dezelfde laptop (zelfde Tailscale-pad) joinen met een tweede Minecraft-account dat niet op de whitelist staat. |
| Verwacht resultaat | `game01` zichtbaar, poort bereikbaar, join lukt voor de gewhiteliste speler en het bronadres is het Tailscale-adres van de laptop. Het niet-gewhiteliste account wordt door de server geweigerd. |
| Werkelijk resultaat | `game01` stond in `tailscale status`; `TcpTestSucceeded : True` via interface `Tailscale`, bronadres `100.119.48.15`. De join lukte. De serverlog telde `1` join sinds de laatste herstart, met bronadres `[/100.119.48.15:`. Het tweede account kreeg in de client "Failed to connect to the server: You are not white-listed on this server!". |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `100.85.34.87  25565  True` (interface `Tailscale`); `grep -c "joined the game"` → `1`; bronadres in de log `[/100.119.48.15:`; `docs/screenshots/Minecraft_MC-01_NOT_WHITELISTED.png` (weigeringsmelding). Vóór het toevoegen aan de groep: `game01` onzichtbaar en poort `False` (zie ook `MC-02`). Geen spelersnaam of UUID in het bewijs. |
| Issue bij afwijking | n.v.t. |

Afbakening: de weigering is gemeten met één tweede (alt-)account op hetzelfde open netwerkpad; de weigeringsregel uit de serverlog is niet apart vastgelegd, om geen spelersnamen in het bewijs te krijgen. Zo is de whitelist als tweede controle naast Tailscale bewezen, niet enkel via configuratie (`IAM-06`).


#### MC-02

| Veld | Waarde |
| --- | --- |
| Test-ID | `MC-02` |
| Datum en uitvoerder | 06-12-2026, 21:07 tot 21:15, Hengda Lin |
| Precondities en identiteit | niet-toegelaten externe gebruiker: testidentiteit buiten `group:minecraft`; RCON uitgeschakeld (`enable-rcon=false`) |
| Concrete actie | `Test-NetConnection` naar `100.85.34.87:25565` buiten de groep; naar `100.85.34.87:25575` in de groep; naar `10.20.27.183:25575` vanaf het werkstation |
| Verwacht resultaat | 25565 geweigerd voor niet-toegelaten gebruiker; 25575 nergens bereikbaar |
| Werkelijk resultaat | 25565 `False` buiten de groep; 25575 `False` via Tailscale en via het labadres |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `100.85.34.87  25565  False` (buiten de groep), `100.85.34.87  25575  False`, `10.20.27.183  25575  False`; positieve controle: `25565  True` in de groep en lokaal |
| Issue bij afwijking | n.v.t. |



#### WEB-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `WEB-01` |
| Datum en uitvoerder | 07-12-2026, ±01:18 tot 01:20, Hengda Lin |
| Precondities en identiteit | uitnodigingspagina (`pp-join-page`, nginx-unprivileged) draait op `media01`, poort `10.20.27.182:8081`; Traefik-route `join.pixelpeak.test` zonder middleware op `edge01`; geen login; werkstation van de beheerder, dat zowel op het lab als op Tailscale zit |
| Concrete actie | `curl.exe http://join.pixelpeak.test/` (Split DNS); `curl.exe --resolve join.pixelpeak.test:80:10.20.27.181 …` (lab) en `--resolve join.pixelpeak.test:80:100.99.30.35 …` (Tailscale) |
| Verwacht resultaat | pagina zichtbaar zonder login, op beide paden |
| Werkelijk resultaat | gewone naam: `<h1>Word PixelPeak-playtester</h1>`; labpad `200`; Tailscale-pad `200` |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `lab: 200`, `tailscale: 200`, de regel `<h1>Word PixelPeak-playtester</h1>` |
| Issue bij afwijking | n.v.t. |

Afbakening: getest met het beheerwerkstation via beide adressen. De test met een gewone tailnetgebruiker op het testlaptop volgt (⏳).

#### WEB-02

| Veld | Waarde |
| --- | --- |
| Test-ID | `WEB-02` |
| Datum en uitvoerder | 07-12-2026, ±01:15 tot 01:20, Hengda Lin |
| Precondities en identiteit | firewall op `media01` met `forward`-regels voor 8080 en 8081 (enkel bron `10.20.27.181`); bronnen: `edge01` (toegestaan), het beheerwerkstation en `game01` (niet toegestaan) |
| Concrete actie | voormeting vóór de regels; `docker ps` en `ss -tlnp` op `media01`; `curl` naar `10.20.27.182:8081` vanaf het werkstation, vanaf `edge01` en vanaf `game01` |
| Verwacht resultaat | container draait op `media01`; enkel `edge01` bereikt poort 8081 |
| Werkelijk resultaat | vóór de regels `200` vanaf het werkstation; erna `000` (time-out) vanaf het werkstation en vanaf `game01`, `200` vanaf `edge01` |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `pp-join-page 10.20.27.182:8081->8080/tcp`; `ss`: `10.20.27.182:8081` luistert; werkstation `000`; `game01 naar media01:8081 = 000`; `edge01` `200`; `nft list chain inet pixelpeak forward` toont 8 regels met `proto-dst` |
| Issue bij afwijking | n.v.t. |

Afbakening: dit bewijst de beperking van de uitnodigingsbackend. Poort 5432 van PostgreSQL is niet gepubliceerd (`Test-NetConnection 10.20.27.182 -Port 5432` geeft `False`)

#### IAM-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `IAM-01` |
| Datum en uitvoerder | 07-12-2026, ±15:50 tot 15:56, Hengda Lin |
| Precondities en identiteit | `admin.pixelpeak.test` via Traefik forward auth (`pp-admin-provider`, authorization flow `pp-admin-authorization` met TOTP-stage, applicatie gebonden aan `pp-it-admins`); identiteiten `pp-itadmin` (in `pp-it-admins`), `pp-playtester` en `pp-mediauser` (niet in `pp-it-admins`); privévensters |
| Concrete actie | als `pp-itadmin` inloggen, TOTP instellen en adminapp openen; nieuwe sessie als `pp-itadmin`; `admin.pixelpeak.test` openen als `pp-playtester` en `pp-mediauser`; `pp-mapviewer` naar `map.pixelpeak.test` als controle |
| Verwacht resultaat | beheerder moet TOTP gebruiken en komt binnen; niet-beheerders geweigerd; kaart blijft zonder TOTP bereikbaar |
| Werkelijk resultaat | adminapp toont `pp-itadmin` en groep `pp-it-admins`; nieuwe sessie vraagt een authenticatiecode; `pp-playtester` en `pp-mediauser` krijgen "Permission denied"; `pp-mapviewer` bereikt de kaart zonder TOTP |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Authentik_pp-itadmin_ADMIN_ALLOWED.png`, `Authentik_pp-itadmin_TOTP_PROMPT.png`, `Authentik_pp-playtester_ADMIN_DENIED.png` (bijgesneden) |
| Issue bij afwijking | n.v.t. |

Afbakening: de TOTP-vraag bij een nieuwe sessie komt uit de standaard loginflow zodra een gebruiker een TOTP-apparaat heeft; de TOTP-stage in de autorisatieflow dwingt af dat een beheerder een apparaat moet instellen. Een IT-beheerder zonder TOTP-apparaat apart testen is niet uitgevoerd (⏳).

#### IAM-02

| Veld | Waarde |
| --- | --- |
| Test-ID | `IAM-02` |
| Datum en uitvoerder | 07-12-2026, ±15:49, Hengda Lin |
| Precondities en identiteit | geen login; adminapp op `media01:8080`, bereikbaar via Traefik `admin.pixelpeak.test`; backendpoort beperkt tot `edge01` (zie `WEB-02`) |
| Concrete actie | `curl.exe` naar `admin.pixelpeak.test` (via `--resolve` naar `edge01`) met `-H "X-authentik-username: pp-itadmin"` en `-H "X-authentik-groups: pp-it-admins"`; zelfde headers rechtstreeks naar `10.20.27.182:8080` vanaf het werkstation |
| Verwacht resultaat | geweigerd of header genegeerd; de adminapp toont geen identiteit |
| Werkelijk resultaat | via Traefik `302` naar `auth.pixelpeak.test`; rechtstreeks naar de backend `000` (time-out) |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `302` (zonder en met gespoofde headers), `000` (backend direct) |
| Issue bij afwijking | n.v.t. |

#### IAM-03

| Veld | Waarde |
| --- | --- |
| Test-ID | `IAM-03` |
| Datum en uitvoerder | 07-12-2026, ±18:10 tot 18:13, Hengda Lin |
| Precondities en identiteit | enrollmentflow `pp-enrollment` (stages: invitation, prompt, user write naar `pp-pending-players`, login); uitnodiging `invite-test-1` (single use, geldig tot 09-12-2026 23:10, gekoppeld aan de flow); privévenster, geen bestaande sessie |
| Concrete actie | uitnodigingslink openen en registreren als `pp-newplayer` (e-mail `pp-newplayer@pixelpeak.test`, labwachtwoord) |
| Verwacht resultaat | account aangemaakt, enkel in `pp-pending-players`, zonder toegang tot applicaties |
| Werkelijk resultaat | account `pp-newplayer` (type Internal, actief); tabblad Groups toont alleen `pp-pending-players`; dashboard na inloggen: "No Applications available" |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Authentik_pp-newplayer_GROUPS.png`, `Authentik_pp-newplayer_EMPTY_DASHBOARD.png` (uitnodigingslinks zijn niet bewaard) |
| Issue bij afwijking | n.v.t. |

Afbakening: de goedkeuring (verplaatsen naar `pp-playtesters`, Tailscale-groep en whitelist) valt onder `IAM-06` (⏳).

#### IAM-04

| Veld | Waarde |
| --- | --- |
| Test-ID | `IAM-04` |
| Datum en uitvoerder | 07-12-2026, 18:09 tot 18:32, Hengda Lin |
| Precondities en identiteit | zelfde flow; Invitation stage met "Continue flow without invitation" uit; positieve controle: `IAM-03` (geldige uitnodiging werkt) |
| Concrete actie | in privévensters openen: (1) de flow zonder token; (2) de link van `invite-test-1` opnieuw na gebruik; (3) een link met gewijzigd token; (4) een uitnodiging met vervaltijd 2 minuten, na afloop |
| Verwacht resultaat | alle vier geweigerd |
| Werkelijk resultaat | alle vier "Request has been denied. Invalid invite/invite not found"; geen registratieformulier |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Authentik_enrollment_NO_INVITE_DENIED.png`; de overige weigeringen gaven dezelfde melding (schermen met `itoken` bewust niet bewaard) |
| Issue bij afwijking | n.v.t. |

Afbakening: een gebruikte uitnodiging wordt bij single use verwijderd, daarom is "hergebruikt" van buiten niet te onderscheiden van "onbekend". Dat is het bedoelde gedrag.

#### IAM-05: nieuwe speler zonder goedkeuring krijgt nergens toegang

| Veld | Waarde |
| --- | --- |
| Test-ID | `IAM-05` |
| Datum en uitvoerder | 07-12-2026, ±21:50–21:55, Hengda Lin |
| Precondities en identiteit | Account `pp-newplayer` is enkel lid van `pp-pending-players`. Het heeft geen lidmaatschap van `pp-media-users` of `pp-playtesters`. Test vanaf de beheer-pc via de labroute (`jellyfin.pixelpeak.test` → `10.20.27.181`). |
| Concrete actie | 1) In een privévenster `http://jellyfin.pixelpeak.test` openen, **Sign in with SSO** kiezen en aanmelden als `pp-newplayer`. 2) Op `media01` de Jellyfin-database read-only uitlezen op de lijst met gebruikersnamen. 3) Op `game01` het aantal vermeldingen in `/data/whitelist.json` van `pp-minecraft` tellen, zonder namen of UUID's te tonen. |
| Verwacht resultaat | Authentik weigert de aanmelding bij Jellyfin. Er ontstaat geen Jellyfin-account voor `pp-newplayer`. De Minecraft-whitelist bevat geen extra speler. |
| Werkelijk resultaat | 1) Authentik toont "Permission denied" voor `pp-newplayer` met "Request has been denied". 2) Gebruikerslijst: `['hengda', 'pp-mediauser']`, zonder `pp-newplayer`. 3) Whitelist telt `1` vermelding, het aantal van de bestaande speler. |
| Status | `PASS` |
| Bewijs | `docs/screenshots/Jellyfin_pp-newplayer_PERMISSION_DENIED.png` (bijgesneden, zonder adresbalk). Uitvoer van de twee opdrachten hierboven in tekst, zonder namen of UUID's. |
| Issue bij afwijking | n.v.t. |

**Afbakening:**
- Het Minecraft-deel bewijst enkel dat de whitelist niet is gegroeid. Het aantal `1` komt overeen met de ene bestaande speler. Er is geen echte joinpoging van `pp-newplayer` gedaan, want dat vraagt een Minecraft-profiel en Tailscale-toegang. Een joinpoging met een niet-gewhitelist account is gemeten onder MC-01 (met een alt-account), niet met pp-newplayer zelf.
- Dat `pp-newplayer` geen Tailscale-identiteit heeft, is een ontwerpkeuze (een Authentik-account is geen tailnetaccount) en geen meting.
- De Jellyfin-gebruikerslijst is read-only uit de SQLite-database gelezen.

#### IAM-06: goedkeuren en offboarden wijzigen enkel de bedoelde rechten

| Veld | Waarde |
| --- | --- |
| Test-ID | `IAM-06` |
| Datum en uitvoerder | 07-12-2026, ±22:05–22:50, Hengda Lin |
| Precondities en identiteit | Account `pp-newplayer` zit enkel in `pp-pending-players`. In Tailscale is `group:minecraft` leeg: het testaccount (een tweede gewoon tailnetaccount) is hiervoor bewust uit de groep gehaald om een schone beginstand te krijgen (voorbereiding, geen resultaat). De Minecraft-whitelist bevat één bestaande testspeler. Uitvoering in de Authentik-adminconsole, de Tailscale-console en op `game01`. |
| Concrete actie | **Goedkeuren:** `pp-newplayer` naar `pp-playtesters` verplaatsen; het testaccount aan `group:minecraft` toevoegen; een publieke testnaam via `MC_WHITELIST` in `.env` toevoegen en de container opnieuw aanmaken. **Offboarden:** `pp-newplayer` terug naar `pp-pending-players`; het testaccount uit `group:minecraft` halen; de testnaam uit `.env` en uit `whitelist.json` (met `jq`) halen en de container opnieuw aanmaken. |
| Verwacht resultaat | Na goedkeuren: enkel `pp-playtesters`, het testaccount in `group:minecraft`, whitelist +1. Geen lidmaatschap van `pp-media-users`, `pp-map-viewers` of `pp-it-admins`. Na offboarden: terug de beginstand. |
| Werkelijk resultaat | Zie tabel hieronder. Alle drie de systemen veranderden precies zoals bedoeld en keerden terug naar de beginstand. |
| Status | `PASS` |
| Bewijs | `Authentik_IAM-06_BASELINE_GROUPS.png`, `Authentik_IAM-06_APPROVED_GROUPS.png`, `Authentik_IAM-06_OFFBOARDED_GROUPS.png`, `Tailscale_IAM-06_GROUP_minecraft_EMPTY.png`, `Tailscale_IAM-06_GROUP_minecraft_APPROVED.png`, `Tailscale_IAM-06_GROUP_minecraft_OFFBOARDED.png`; tellingen van `whitelist.json` in de tabel. Naam en e-mailadres geblurd. |
| Issue bij afwijking | n.v.t. |

| Fase | Authentik (`pp-newplayer`) | Tailscale `group:minecraft` | Whitelist (aantal) |
|---|---|---|---|
| Vóór | `pp-pending-players` | leeg | `1` |
| Na goedkeuren | `pp-playtesters` | 1 lid (testaccount) | `2` (publieke testnaam) |
| Na offboarden | `pp-pending-players` | leeg (`0`) | `1` |

**Afbakening:**
- Goedkeuren en offboarden zijn drie losse handelingen in drie systemen (Authentik, Tailscale, whitelist). Niets koppelt ze automatisch; automatisering is niet gebouwd (⏳).
- Whitelist: er is geen RCON en geen console-pipe (bewust). Toevoegen gaat via `MC_WHITELIST` in `.env` plus herstart. De image voegt namen alleen samen met `whitelist.json`, dus verwijderen uit `.env` volstaat niet en vraagt een ingreep op het bestand. De telling `2` verscheen pas na een extra herstart. Waarom het eerst `1` bleef, is niet vastgesteld.
- Het effect op de verbinding is niet in dezelfde sessie gemeten, maar wel op dezelfde manier getest: in de groep bereikt het account `game01:25565` (`VPN-02`, `MC-01`), buiten de groep niet (`VPN-03`, `MC-02`).
- Een Authentik-account heeft geen Tailscale-identiteit; de koppeling gebeurt door de beheerder via het tweede testaccount.


#### MAP-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `MAP-01` |
| Datum en uitvoerder | 07-12-2026, ±19:05, Hengda Lin |
| Precondities en identiteit | `pp-mapviewer`, lid van `pp-map-viewers`, nieuwe sessie via de labroute; kaartservice `pp-world-map` op `game01:8082`; router `map` met middleware `authentik-fwd` |
| Concrete actie | `http://map.pixelpeak.test` openen en aanmelden |
| Verwacht resultaat | de gegenereerde kaart is zichtbaar |
| Werkelijk resultaat | de pagina "PixelPeak wereldkaart" met de hoogtekaart (625 chunks, momentopname van 07-12-2026 17:50) wordt getoond |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Authentik_pp-mapviewer_MAP_ALLOWED.png` (kaart, 19:05); identiteit in een nieuwe sessie van dezelfde gebruiker (19:18): `Authentik_pp-mapviewer_MAP_IDENTITY.png` (aanmelding als `pp-mapviewer`) en `Authentik_pp-mapviewer_MAP_DASHBOARD.png` (enkel `PixelPeak Map` beschikbaar, geen Jellyfin of beheer) |
| Issue bij afwijking | n.v.t. |

Opmerking: getest via de labroute; het Tailscale-pad komt aan bod in `VPN-01` ⏳.

#### MAP-02

| Veld | Waarde |
| --- | --- |
| Test-ID | `MAP-02` |
| Datum en uitvoerder | 07-12-2026, ±19:07, Hengda Lin |
| Precondities en identiteit | `pp-mediauser`, aangemeld, geen lid van `pp-map-viewers` |
| Concrete actie | `http://map.pixelpeak.test` openen |
| Verwacht resultaat | toegang geweigerd door Authentik |
| Werkelijk resultaat | Authentik toont "Permission denied" met gebruiker `pp-mediauser`; de kaartservice wordt niet bereikt |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Authentik_pp-mediauser_MAP_DENIED.png` (adresbalk afgesneden) |
| Issue bij afwijking | n.v.t. |

**Aanvulling (08-12-2026, ±02:13 tot 02:15, Hengda Lin): lidmaatschap van `pp-playtesters` alleen volstaat niet.** Bij controle in Authentik bleek `pp-playtester` naast `pp-playtesters` ook in `pp-map-viewers` te zitten, waardoor die gebruiker de kaart wel mocht zien en dus niets bewees over `pp-playtesters`. Het lidmaatschap van `pp-map-viewers` is verwijderd; `pp-playtester` zat daarna enkel in `pp-playtesters`. Daarna is `http://map.pixelpeak.test` geopend en aangemeld als `pp-playtester`: Authentik toont "Permission denied" ("Request has been denied."). Positieve controle: `pp-mapviewer` (lid van `pp-map-viewers`) ziet de kaart (zie hierboven). Bewijs: `docs/screenshots/Authentik_MAP-02_pp-playtester_GROUPS.png` en `docs/screenshots/Authentik_MAP-02_pp-playtester_DENIED.png` (adresbalk afgesneden). Het lidmaatschap van `pp-map-viewers` is niet teruggezet: `pp-playtester` is voortaan een zuivere playtester.

#### MAP-03

| Veld | Waarde |
| --- | --- |
| Test-ID | `MAP-03` |
| Datum en uitvoerder | 07-12-2026, ±19:00, Hengda Lin |
| Precondities en identiteit | geen login; `game01` nftables met `forward`-chain voor poort 8082 (enkel bron `edge01`); route `map` op `edge01` |
| Concrete actie | (a) `curl` naar `10.20.27.183:8082` vanaf werkstation en `media01`; (b) dezelfde `curl` vanaf `edge01`; (c) `curl.exe` naar `map.pixelpeak.test` (via `--resolve` naar `edge01`) met `-H "X-authentik-username: pp-itadmin"` en `-H "X-authentik-groups: pp-map-viewers"` |
| Verwacht resultaat | (a) niet bereikbaar, (b) bereikbaar, (c) geen toegang, header wordt niet vertrouwd |
| Werkelijk resultaat | (a) `000` (time-out) vanaf werkstation en vanaf `media01`; (b) `200` vanaf `edge01`; (c) `302` naar Authentik, zowel zonder als met gespoofde headers |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `journalctl -k` op `game01`: regels `nft-drop-fwd:` met bron `10.20.27.182` en `10.21.2.100` (bestemming na DNAT: container `172.19.0.2:8080`); `nft list chain inet pixelpeak forward` toont de twee 8082-regels |
| Issue bij afwijking | n.v.t. |

Opmerking: een `curl` op `game01` zelf geeft `200`; lokaal verkeer loopt niet door de `forward`-chain en dat is bedoeld. De poort is gepubliceerd op het LAN-adres van `game01` (`10.20.27.183:8082`), niet op `0.0.0.0`.

#### JEL-01

| Veld | Waarde |
| --- | --- |
| Test-ID | `JEL-01` |
| Datum en uitvoerder | 07-12-2026, ±20:39 tot 20:51, Hengda Lin |
| Precondities en identiteit | `pp-mediauser`, lid van `pp-media-users`; Authentik-applicatie `Jellyfin` met binding op die groep; SSO-plugin (fork van K0lin, 5.1.1) met provider `pixelpeak`; bibliotheek `PixelPeak Media` met een zelfgegenereerd testbestand (`ffmpeg`, 20 s); labroute `http://jellyfin.pixelpeak.test`, nieuw privévenster |
| Concrete actie | knop "Sign in with SSO" gekozen, aangemeld bij Authentik als `pp-mediauser`, testbestand afgespeeld |
| Verwacht resultaat | terugkeer in Jellyfin als `pp-mediauser`, bibliotheek zichtbaar, beeld en geluid spelen |
| Werkelijk resultaat | ingelogd als `pp-mediauser`; bibliotheek `PixelPeak Media` met `pixelpeak-test`; beeld en geluid speelden af |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Jellyfin_pp-mediauser_PERMISSION_ALLOWED.png` (bibliotheek met testbestand); gebruikerslijst Jellyfin na de login: `['hengda', 'pp-mediauser']` |
| Issue bij afwijking | n.v.t. |

Afbakening: getest via de labroute; het Tailscale-pad volgt onder `VPN-01` (⏳). Tijdens de inrichting faalde de login eerst met `invalid_client` (providerconfiguratie in de plugin niet opgeslagen) en daarna met `Error contacting userinfo endpoint: Forbidden` (scope `openid profile email` ontbrak). Beide zijn configuratiefouten die vóór deze testuitvoering zijn hersteld.

#### JEL-02

| Veld | Waarde |
| --- | --- |
| Test-ID | `JEL-02` |
| Datum en uitvoerder | 07-12-2026, ±20:55, Hengda Lin |
| Precondities en identiteit | `pp-playtester`, geen lid van `pp-media-users`; positieve controle: `JEL-01` (lid van de groep komt binnen) |
| Concrete actie | "Sign in with SSO" gekozen en aangemeld als `pp-playtester` |
| Verwacht resultaat | Authentik weigert; geen Jellyfin-sessie en geen Jellyfin-account |
| Werkelijk resultaat | Authentik toont "Permission denied" voor `pp-playtester`; de gebruikerslijst van Jellyfin bleef `['hengda', 'pp-mediauser']` |
| Status | `PASS` |
| Bewijs (beknopt, geredigeerd) | `docs/screenshots/Jellyfin_pp-playtester_PERMISSION_DENIED.png` (bijgesneden); gebruikerslijst Jellyfin na de poging |
| Issue bij afwijking | n.v.t. |

Afbakening: de weigering gebeurt in Authentik via de binding op de applicatie, niet in Jellyfin. Het Tailscale-pad volgt onder `VPN-04` (⏳).

#### SEC-01 – Guest bereikt geen interne of managementzone

| Veld | Waarde |
|---|---|
| Datum / uitvoerder | 08-12-2026 / Hengda Lin |
| Precondities | Alle drie de VM's draaien; nftables en Docker-poortpublicatie zoals in de matrix. Geen aparte Guest-zone in het lab: als niet-vertrouwde bron gebruik ik `game01` en `media01` (niet het beheerwerkstation `10.21.2.100`, want dat is het enige SSH-adres) ⏳ benadering |
| Identiteit | geen (rechtstreekse TCP-verbinding vanaf een VM) |
| Actie | TCP-connect (`/dev/tcp`, time-out 3 s) naar interne VM-poorten, SSH, de Proxmox-host en de positieve controle `edge01:80` |
| Verwacht | alles DICHT behalve `edge01:80`; Proxmox idealiter DICHT |
| Status | **`FAIL`** (deels) – issue #1 |

Resultaat vanaf `game01`:

```text
10.20.27.181:22 DICHT        10.20.27.182:8080 DICHT
10.20.27.182:22 DICHT        10.20.27.182:8081 DICHT
10.20.27.182:5432 DICHT      10.20.27.182:8096 DICHT
10.20.27.182:9000 DICHT      10.20.27.181:80 OPEN (positieve controle)
10.20.27.9:22 OPEN           10.20.27.9:8006 OPEN
proxmox-login: 200
```

Resultaat vanaf `media01`:

```text
10.20.27.181:22 DICHT   10.20.27.183:22 DICHT
10.20.27.183:8082 DICHT 10.20.27.9:8006 OPEN
```

**Conclusie.** De VM-zone en alle backendpoorten zijn dicht voor een niet-vertrouwde bron; alleen de bedoelde publieke route (`edge01:80`) werkt. De Proxmox-host (SSH `22` en webinterface `8006`) is echter bereikbaar vanaf het labnetwerk. Dat valt onder het onderdeel "managementzone" van deze test en is dus niet gehaald.

**Afbakening en restrisico.** De Proxmox-host is een door de docent aangeboden machine; §4.1 verbiedt het wijzigen van de aangeduide managementinterface of uplink. De Proxmox-firewall is bewust niet ingeschakeld (uitsluitrisico op een geneste host in het cluster van de docent). Zie R06 (webinterface), R09 (root-SSH op de host) en matrixregel F21b. Mondeling advies van de docent (08-12-2026): de host zo weinig mogelijk wijzigen en er geen Tailscale of andere applicatie op zetten; er zijn andere manieren om bij de host te komen. Daarom is de host bewust ongewijzigd en loopt het beheer via `edge01` (getest 08-12-2026, `docs/operations/management-policy.md`). De test blijft `FAIL`, want de bevinding zelf is er nog. ⏳ Of de docent de host buiten het bereik van `SEC-01` plaatst (dan `PASS` met gedocumenteerde uitzondering) is niet schriftelijk bevestigd.

Bewijs: `docs/screenshots/Terminal_SEC-01_game01_PROXMOX_OPEN.png` en `docs/screenshots/Terminal_SEC-01_media01_PROXMOX_OPEN.png` (geen secrets of publieke IP's zichtbaar).

#### SEC-02 – Staff of playtester kan geen beheerinterface bereiken

| Veld | Waarde |
|---|---|
| Datum / uitvoerder | 08-12-2026 / Hengda Lin |
| Precondities | Test-playtester en `pp-mediauser` bestaan; testlaptop (buiten het lab, tailnet) en een wegwerp-SSH-sleutel die niet geautoriseerd is |
| Actie | a) SSH met niet-geautoriseerde sleutel naar `hengda@` en `root@` `edge01`; b) via Tailscale vanaf de testlaptop TCP naar `edge01:22`, `game01:22` en `10.20.27.9:8006`; c) als `pp-mediauser` `http://auth.pixelpeak.test/if/admin/` openen |
| Verwacht | a) `Permission denied (publickey)`; b) alle drie `False`; c) geen beheerinterface |
| Werkelijk | a) beide `Permission denied (publickey)`; b) `100.99.30.35:22 False`, `100.85.34.87:22 False`, `10.20.27.9:8006 False`; c) gebruikersdashboard met enkel de tegel Jellyfin |
| Status | **`PASS`** |

Bewijs: `docs/screenshots/Authentik_SEC-02_PP-MEDIAUSER_NO_ADMIN.png`. Ook al bewezen: Traefik-dashboard `404` (PRX-03), adminapp geweigerd zonder IT-groep en TOTP (IAM-01), playtester SSH `False` (VPN-04).

**Afbakening.** Dit slaat op beheerinterfaces van het eigen ontwerp en op de Tailscale-route. Dat de Proxmox-host vanaf het labnetwerk zelf bereikbaar is, staat bij `SEC-01` (issue #1). De wegwerpsleutel is na de test verwijderd.

#### FAIL-01 – Veilig gedrag bij uitval van Authentik/outpost

| Veld | Waarde |
|---|---|
| Datum / uitvoerder | 08-12-2026 / Hengda Lin |
| Precondities | Authentik server, worker en PostgreSQL gezond; bestaande Jellyfin-sessie van `pp-mediauser` open in venster A |
| Actie | `docker compose stop server worker` op `media01` (PostgreSQL blijft draaien); daarna `admin`, `map` en `join` opvragen, nieuwe Jellyfin-SSO-login proberen, bestaande sessie hergebruiken; herstel met `docker compose start server worker` |
| Verwacht | `admin` en `map` geven geen inhoud (fail-closed); `join` blijft `200`; nieuwe Jellyfin-login mislukt; bestaande sessie gedraagt zich afzonderlijk beschreven |
| Status | **`PASS`** |

| Controle tijdens uitval | Resultaat |
|---|---|
| `http://admin.pixelpeak.test/` | geen respons binnen 8 s; met 60 s time-out: `500` na circa 30 s |
| `http://map.pixelpeak.test/` | idem: `500` na circa 30 s |
| `http://join.pixelpeak.test/` | `200` (statische pagina, onafhankelijk van Authentik) |
| Nieuwe Jellyfin-SSO-login (nieuw privévenster) | `Error processing request.`, geen toegang |
| Bestaande Jellyfin-sessie (venster A) | blijft werken; testbestand speelt af |

| Controle na herstel | Resultaat |
|---|---|
| `admin` en `map` | `302` naar de Authentik-login |
| `join` | `200` |
| Authentik-dashboard (bestaande Authentik-sessie) | werkt weer, tegel Jellyfin zichtbaar |

Bewijs: `docs/screenshots/Terminal_FAIL-01_UITVAL_HTTP500.png`, `docs/screenshots/Jellyfin_FAIL-01_SSO_ERROR.png`, `docs/screenshots/Jellyfin_FAIL-01_BESTAANDE_SESSIE_SPEELT_AF.png`, `docs/screenshots/Terminal_FAIL-01_HERSTEL_302.png`.

**Interpretatie.** Traefik beslist via forward auth bij elke aanvraag of de gebruiker door mag. Zonder bereikbare outpost kan die beslissing niet genomen worden en geeft Traefik een foutcode in plaats van inhoud door: de route sluit veilig. Nieuwe Jellyfin-logins hangen af van de OIDC-flow met Authentik en mislukken dus ook. De publieke uitnodigingspagina is statisch en heeft Authentik niet nodig.

**Afbakening.**

- Een bestaande Jellyfin-sessie blijft geldig tijdens de uitval: Jellyfin controleert zijn eigen sessietoken en vraagt Authentik pas opnieuw bij een nieuwe login. Gevolg: een in Authentik gedeactiveerde gebruiker kan zijn lopende Jellyfin-sessie behouden tot die verloopt of in Jellyfin ingetrokken wordt (zie `enrollment-lifecycle.md`).
- De foutrespons komt na circa 30 s (time-out van de forward-auth-aanroep). Dat is veilig maar traag; een kortere time-out is een mogelijke verbetering ⏳.
- Het lokale break-glassaccount in Jellyfin is tijdens de uitval niet getest ⏳.
- Gezondheidscontrole van de containers (`healthy`) na herstel: de eerste `docker compose ps` toonde nog `health: starting`; de HTTP-controle (`302`) bevestigt dat de routes weer werken.

#### PVE-01 – De drie VM's blijven binnen het resourcebudget

| Veld | Waarde |
|---|---|
| Datum / uitvoerder | 08-12-2026 / Hengda Lin |
| Precondities | Drie VM's draaien; Proxmox-host `EnterpriseNetworking` (5 vCPU, 14,9 GB RAM, 62,5 GiB ZFS-pool); alleen leescommando's op de host |
| Actie | Toegewezen resources opvragen (`qm list`, `qm config`), hostgebruik meten (`free`, `pvesm status`, `df`), gebruik in de VM's en containers meten (`free`, `df`, `docker stats`), en de host meten onder belasting met `vmstat 5 14` en `top` (Minecraft: rondlopen en chunks genereren) en met `vmstat 5 8` (Jellyfin: direct play van het testbestand) |
| Verwacht | Som toewijzingen binnen 5 vCPU, 15 GB RAM en 75 GB schijf; geen swapping; minstens 15 GB vrije opslag; containerlimieten binnen de opdracht |
| Status | **`PASS`** |

**Toewijzing**

| VM | vCPU | RAM | Schijf |
|---|---:|---:|---:|
| `edge01` | 1 | 1536 MB | 10 GB |
| `media01` | 2 | 5632 MB | 28 GB |
| `game01` | 2 | 3584 MB | 12 GB |
| **Totaal** | **5** | **10752 MB** | **50 GB** |

Geen ballooninginstelling aanwezig in `qm config` ⏳ bevestigen in de VM-opties.

**Gebruik in rust**

| Meting | Waarde |
|---|---|
| Host: swap | 0 (geen swap) |
| Host: RAM in gebruik / beschikbaar | circa 12,2 GB van 14,9 GB / 2,7 GB (inclusief ZFS-cache) |
| Host: vrije opslag | 46 GB (`df -h /`), pool 62,5 GiB |
| `edge01` | 1,5 GB RAM waarvan 473 MB gebruikt; schijf 25 % |
| `media01` | 5,4 GB RAM waarvan 1,5 GB gebruikt; schijf 27 % |
| `game01` | 3,4 GB RAM waarvan 1,6 GB gebruikt; schijf 31 % |
| Gasten: swap gebruikt | 0 in alle drie |

**Containerlimieten en gebruik**

| Container | Gebruik | Limiet |
|---|---:|---:|
| Minecraft | 1,02 GiB (piek 1,11 GiB) | 2,5 GiB |
| Wereldkaart | 3,2 MiB | 64 MiB |
| Jellyfin | 347 MiB (piek 376 MiB) | 1,5 GiB |
| Authentik server / worker / PostgreSQL | 271 / 142 / 88 MiB | 1 GiB / 768 MiB / 512 MiB |
| Adminapp / uitnodigingspagina | 11 / 3 MiB | 64 MiB elk |

**Onder belasting (host, `vmstat`)**

| Scenario | `si`/`so` | CPU-idle (minimum) | `wa` (maximum) | Vrij geheugen |
|---|---|---:|---:|---|
| Minecraft: rondlopen, chunkgeneratie (`vmstat 5 14`, `top`) | 0 / 0 | 59 % | 2 % | circa 2,6 GiB, stabiel |
| Jellyfin: direct play, twee keer (`vmstat 5 8`) | 0 / 0 | 38 % | 14 % | circa 2,6 GiB, stabiel |

`top`-momentopname tijdens Minecraft: load average 2,54 op 5 kernen, `game01` (kvm) 167 % van maximaal 200 %, geen swap. Minecraft-container piekte op 153 % CPU.

Bewijs: `docs/screenshots/Proxmox_PVE-01_ALLOCATIE.png`, `Proxmox_PVE-01_HOST_RESOURCES.png`, `Proxmox_PVE-01_LOAD_MINECRAFT_VMSTAT_TOP.png`, `Proxmox_PVE-01_LOAD_JELLYFIN_VMSTAT.png`, `Terminal_PVE-01_DOCKERSTATS_GAME01.png`, `Terminal_PVE-01_DOCKERSTATS_MEDIA01.png`.

**Afbakening en restrisico's.**

- Minecraft en Jellyfin zijn **afzonderlijk** belast, niet tegelijk. Gelijktijdige piekbelasting is niet gemeten ⏳.
- De host heeft geen swap: een tekort aan geheugen zou direct tot een OOM leiden. De gemeten marge (2,6 GiB beschikbaar) is voldoende voor deze belasting.
- De VM-schijven zijn thin. Nu is 46 GB vrij; zouden de gasten hun schijven volledig vullen, dan blijft ongeveer 7 GiB vrij, minder dan de 15 GB uit §4.1. Er zijn geen quota's ingesteld ⏳.
- De Authentik-worker toonde 46 % CPU op het eerste meetmoment omdat hij net herstart was (FAIL-01); daarna 0,2 tot 0,4 %.
- Transcoding is niet gemeten (direct play, buiten de scope).


**Herstartproef (08-12-2026, ±01:30 tot 01:55, Hengda Lin).** Elke VM afzonderlijk herstart met `sudo reboot`; de Proxmox-host zelf niet (cluster van de docent).

| VM | Voor | Na herstart | Controle vanaf het werkstation |
|---|---|---|---|
| `game01` | `docker`, `nftables` en `tailscaled` `enabled`; Minecraft `healthy` | beide containers `Up` na 15 s; Minecraft `health: starting` en later `healthy`; tabel `inet pixelpeak` aanwezig; node terug in Tailscale (`100.85.34.87`) | `25565` eerst `False` (server nog aan het starten), daarna `True`; kaartbackend `8082` `False` (bedoeld) |
| `media01` | idem; zes containers `healthy` of `Up` | alle zes terug zonder ingreep; Authentik-server `healthy` na ±1 min, worker `healthy` binnen 9 min; firewalltabel aanwezig | `join` `200`, `admin` `302`, `map` `302`, Jellyfin `200`; poorten `8080`, `8081`, `8096`, `9000` en `5432` alle `False` |
| `edge01` | idem; vier containers `Up` | vier containers `Up` na 53 s; tabel `inet pixelpeak` aanwezig; luistert op `53` en `80` op het labadres en op het Tailscale-adres | `join` `200`, `admin` `302`, `map` `302`, Jellyfin `200`; DNS (`nslookup`): labadres geeft Jellyfin `10.20.27.181` en Minecraft `10.20.27.183`, Tailscale-adres geeft `100.99.30.35` |

Status herstartproef: **`PASS`** (alle diensten, firewall en routes kwamen zonder handmatige ingreep terug).

Bewijs: `docs/screenshots/Terminal_PVE-01_REBOOT_game01_0min_GEREDIGEERD.png`, `…_game01_1min_GEREDIGEERD.png`, `…_media01_0min.png`, `…_media01_1_en_9min.png`, `…_media01_ROUTES_POORTEN.png`, `…_edge01_VOOR.png`, `…_edge01_NA_1min.png`, `…_edge01_NA_2min.png`, `…_edge01_ROUTES.png`, `…_edge01_DNS_NSLOOKUP.png` (allemaal `Terminal_PVE-01_REBOOT_`-bestanden).

**Afbakening.**

- De VM's zijn één voor één herstart, niet alle drie tegelijk, en niet de Proxmox-host (docent). Volledig herstel na een uitval van de hele host is dus niet bewezen ⏳.
- De Minecraft-wereld is bij deze herstart niet opnieuw gecontroleerd; dat bewijs staat bij de eerdere `docker compose down` en `up -d` (zie §4, *Overige metingen*). De join via Tailscale na de herstart is niet herhaald ⏳.
- `Resolve-DnsName -Server 10.20.27.181` gaf op het beheerwerkstation het Tailscale-adres terug, terwijl `nslookup` correct het labadres gaf. Oorzaak: het werkstation draait Tailscale, dat een eigen DNS-regel voor `pixelpeak.test` plaatst die `Resolve-DnsName` volgt; `nslookup` omzeilt die. De DNS-servers zelf zijn dus correct. Bevestigd met `Get-DnsClientNrptPolicy`: de regel voor `.pixelpeak.test` wijst naar `100.100.100.100`.
- Het beheerwerkstation bereikt het lab via de VPN van school (NetBird, VLAN 20/10) en draait ook Tailscale (eigenaaraccount). Dat is de reden dat het geen Guest-toestel kan zijn voor `SEC-01`.




#### Tussentijds bewijs forward auth (voorbereiding op `MAP-01`, `MAP-02`, `IAM-02`)

Op 07-12-2026 (±00:50 tot 01:00, Hengda Lin) is de forward auth van Traefik met Authentik getest op `map.pixelpeak.test`, met `whoami` (`pp-whoami`, geen gepubliceerde poort, alleen bereikbaar vanuit Traefik) als tijdelijke stand-in voor de kaartservice. Dit was de voorloper van `MAP-01`, `MAP-02` en `IAM-02`; vervangen door de uitvoeringen hierboven (07-12-2026, met de echte kaartservice).

| Identiteit | Actie | Resultaat |
| --- | --- | --- |
| geen login | `curl.exe http://map.pixelpeak.test/` | `302` naar `auth.pixelpeak.test/application/o/authorize/…`, geen backendinhoud |
| geen login, met eigen headers | zelfde `curl.exe` met `-H "X-Authentik-Username: pp-itadmin"` en `-H "X-Authentik-Groups: pp-it-admins"` | zelfde `302`: aangeleverde identiteitsheaders geven geen toegang |
| `pp-mapviewer` (lid van `pp-map-viewers`) | `http://map.pixelpeak.test/` in de browser na inloggen | backend bereikt; `X-Authentik-Username: pp-mapviewer` en `X-Authentik-Groups: pp-map-viewers` komen door |
| `pp-mediauser` (niet in `pp-map-viewers`) | zelfde URL na inloggen | Authentik toont "Permission denied", backend niet bereikt |

Bewijs: `docs/screenshots/Authentik_pp-mapviewer_PERMISSION_ALLOWED.png` en `docs/screenshots/Authentik_pp-mediauser_PERMISSION_DENIED.png` (sessiecookie en uid geredigeerd). Het weigeren gebeurt in Authentik, vóór de backend.

### Tussentijds bewijs adminapp achter Authentik (07-12-2026)

Uitvoerder: Hengda Lin. Omgeving: pc in Tailscale (admin pc), HTTP naar `admin.pixelpeak.test` via edge01 (Traefik forwardAuth, embedded outpost, provider `pp-admin-provider`, flow `pp-admin-authorization`, applicatie gebonden aan groep `pp-it-admins`).

| Controle | Verwacht | Resultaat |
|---|---|---|
| `curl` zonder login naar `admin.pixelpeak.test` | 302 naar `auth.pixelpeak.test` | PASS (302) |
| `curl` met gespoofde `X-authentik-*` headers | 302, headers geven geen toegang | PASS (302) |
| `pp-itadmin` (TOTP ingesteld en gebruikt) | adminapp toont `pp-itadmin` en groep `pp-it-admins` | PASS |
| Nieuwe sessie `pp-itadmin` | vraagt authenticatiecode | PASS |
| `pp-playtester` | Permission denied | PASS |
| `pp-mediauser` | Permission denied | PASS |
| `pp-mapviewer` naar `map.pixelpeak.test` | toegang zonder TOTP, kaart ongewijzigd | PASS |

Opmerking: dit tussentijdse bewijs is samengevat in `IAM-01` en `IAM-02` hierboven. De TOTP-vraag bij een nieuwe sessie komt uit de standaard loginflow zodra een gebruiker een TOTP-apparaat heeft.

Bewijs: `docs/screenshots/Authentik_pp-itadmin_ADMIN_ALLOWED.png`, `Authentik_pp-itadmin_TOTP_PROMPT.png`, `Authentik_pp-playtester_ADMIN_DENIED.png` (bijgesneden).

#### Overige metingen

De statische hostmeting van 04-12-2026 (`docs/architecture/resource-budget.md` §5) is vervangen door de meting onder belasting in `PVE-01`.
Op 06-12-2026 verbonden met een Minecraft Java-client (versie 26.3) via `10.20.27.183`; de wereld bleef behouden na `docker compose down` en `up -d`. Dat is lokaal bewijs; de join via Tailscale en de weigering van een niet-gewhiteliste speler staan onder `MC-01` (`PASS`).



