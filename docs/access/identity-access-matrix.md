# Identity- en toegangsmatrix

**Laatst bijgewerkt:** 08-12-2026
**Status:** opgesteld uit de uitgevoerde acceptatietests (`docs/testing/acceptance-tests.md`). Elke cel verwijst naar een test; wat niet gemeten is, staat als ⏳.

Dit document zegt wie (welke identiteit, via welke groep) bij welke dienst mag, en welke laag die beslissing neemt. De netwerkkant (zones, poorten, firewall) staat in `docs/network/zones-access-matrix.md`; de Tailscale-policy in `docs/access/tailscale-policy.md`; de levenscyclus in `docs/access/enrollment-lifecycle.md`.

## 1. Vier onafhankelijke toegangslagen

Een Authentik-groep geeft **nooit** netwerk- of serverrechten. Elke laag wordt apart toegekend en apart ingetrokken.

| Laag | Wie beslist | Wat het regelt | Toegekend via |
| --- | --- | --- | --- |
| Authentik-groep + applicatiebinding | Authentik (forward auth of OIDC) | toegang tot Jellyfin, wereldkaart en adminapp | groepslidmaatschap in Authentik |
| Tailscale-groep | Tailscale-policy | welke tailnetgebruiker welke VM-poort ziet (o.a. Minecraft `25565`) | `group:minecraft` in de Tailscale-policy |
| Minecraft-whitelist | Minecraft-server | wie effectief mag joinen | `MC_WHITELIST` in `.env` en `whitelist.json` op `game01` |
| SSH-sleutel | `sshd` + hostfirewall | beheer van de VM's | publieke sleutel van `hengda`, enkel vanaf het beheeradres |

Een Authentik-account is geen tailnetaccount (ontwerpkeuze, zie `IAM-05`): de koppeling tussen beide legt de beheerder bij het goedkeuren.

## 2. Groepen en applicatiebindingen (Authentik)

| Groep | Bedoeld voor | Gebonden aan | Bewijs |
| --- | --- | --- | --- |
| `pp-pending-players` | nieuw ingeschreven kandidaten, nog geen rechten | geen enkele applicatie | `IAM-03`, `IAM-05` |
| `pp-playtesters` | goedgekeurde Minecraft-playtesters | geen enkele applicatie (⏳ bevestigen in Authentik bij Applications); de groep is een label voor de beheerder, Minecraft-toegang loopt via Tailscale-groep en whitelist | `IAM-06`; geen Jellyfin-toegang zonder `pp-media-users` (`JEL-02`), geen kaart zonder `pp-map-viewers` (`MAP-02`, aanvulling 08-12-2026) |
| `pp-media-users` | Jellyfin-gebruikers | applicatie `Jellyfin` (binding op de groep) | `JEL-01`, `JEL-02` |
| `pp-map-viewers` | wereldkaart bekijken | applicatie `PixelPeak Map` (forward auth) | `MAP-01`, `MAP-02` |
| `pp-it-admins` | beheerders | adminapp via forward auth, authorization flow met TOTP-stage | `IAM-01` |

Het veld *Group* op een Authentik-applicatie is alleen een label op het dashboard; de toegang zit in het tabblad *Policy / Group / User Bindings* (runbook §18.5).

## 3. Testidentiteiten

| Identiteit | Rol | Authentik-groepen | Gebruikt in |
| --- | --- | --- | --- |
| `pp-newplayer` | kandidaat, pending | enkel `pp-pending-players` | `IAM-03`, `IAM-05`, `IAM-06` |
| `pp-playtester` | playtester | enkel `pp-playtesters`. Tot 08-12-2026 02:13 zat de gebruiker ook in `pp-map-viewers`; dat lidmaatschap is voor de aanvullende test van `MAP-02` verwijderd en niet teruggezet | `VPN-04`, `JEL-02`, `IAM-01`, `MAP-02` |
| `pp-mediauser` | media-gebruiker | `pp-media-users`; niet in `pp-map-viewers` en `pp-it-admins` | `VPN-01`, `JEL-01`, `MAP-02`, `SEC-02` |
| `pp-mapviewer` | kaartbezoeker | `pp-map-viewers` | `MAP-01`, `IAM-01` |
| `pp-itadmin` | IT-beheerder | `pp-it-admins`, TOTP-apparaat ingesteld | `IAM-01`, `IAM-02` |

Buiten Authentik:

| Identiteit | Systeem | Rol |
| --- | --- | --- |
| `akadmin` | Authentik | initiële beheerder (aangemaakt bij de eerste setup) |
| `hengda` | Jellyfin (lokaal) | lokale beheerder, omzeilt SSO: risico R21 |
| `hengda` | SSH op de drie VM's | beheerder met eigen sleutel |
| tailnetaccount van de beheerder (Owner) | Tailscale | beheer van de policy; werkstation |
| tweede tailnetaccount (Member) | Tailscale | testidentiteit; wisselend in/buiten `group:minecraft` |

## 4. Toegangsmatrix per identiteit

`J` = Jellyfin, `Kaart` = `map.pixelpeak.test`, `Admin` = `admin.pixelpeak.test`, `Join` = `join.pixelpeak.test`.

| Identiteit | Join | J | Kaart | Admin | Authentik-beheer | Minecraft (netwerk) | SSH naar VM's |
| --- | --- | --- | --- | --- | --- | --- | --- |
| geen login | ja (`WEB-01`) | login zichtbaar, geen inhoud (`VPN-01`) | 302 naar login (`PRX-01`, `IAM-02`) | 302 naar login (`IAM-02`) | n.v.t. | nee (`MC-02`) | nee |
| `pp-newplayer` (pending) | ja | geweigerd (`IAM-05`) | ⏳ niet apart getest | ⏳ niet apart getest | dashboard zonder applicaties (`IAM-03`) | niet in whitelist (`IAM-05`) | nee |
| `pp-playtester` | ja | geweigerd (`JEL-02`) | geweigerd (`MAP-02`, aanvulling) | geweigerd (`IAM-01`) | n.v.t. | ja op TCP-niveau, in `group:minecraft` (`VPN-02`) | nee, `22 False` (`VPN-04`) |
| `pp-mediauser` | ja | ja (`JEL-01`) | geweigerd (`MAP-02`) | geweigerd (`IAM-01`) | enkel tegel Jellyfin (`SEC-02`) | nee, buiten de groep (`VPN-03`) | nee |
| `pp-mapviewer` | ja | ⏳ niet apart getest | ja (`MAP-01`) | ⏳ | enkel tegel `PixelPeak Map` (`MAP-01`) | nee | nee |
| `pp-itadmin` | ja | ⏳ niet apart getest | ⏳ niet apart getest | ja, met TOTP (`IAM-01`) | ⏳ niet getest | n.v.t. | nee: Authentik-rol geeft geen SSH |
| `hengda` (SSH-sleutel) | n.v.t. | lokaal beheer (R21) | n.v.t. | n.v.t. | n.v.t. | n.v.t. | ja, enkel sleutel vanaf het beheeradres (`MGT-01`) |
| onbevoegde SSH-sleutel | n.v.t. | n.v.t. | n.v.t. | n.v.t. | n.v.t. | n.v.t. | `Permission denied (publickey)` (`SEC-02`) |

Een cel met ⏳ betekent: niet gemeten, dus geen bewering. De ontwerpintentie is dat die cellen "geweigerd" zijn, omdat de bindings enkel op de groepen hierboven staan.

## 5. Lidmaatschap van `pp-playtesters` geeft op zichzelf geen toegang

De opdracht (§6.6) eist het bewijs dat lidmaatschap van `pp-playtesters` op zichzelf geen kaart- of Jellyfin-toegang geeft.

- Jellyfin: `pp-playtester` is geen lid van `pp-media-users`; Authentik weigert ("Permission denied", `JEL-02`).
- Kaart: `pp-playtester` zat eerst ook in `pp-map-viewers`. Dat lidmaatschap is op 08-12-2026 om 02:13 verwijderd, waarna `pp-playtester` enkel in `pp-playtesters` zat. Bij `map.pixelpeak.test` toonde Authentik daarna "Permission denied" (`MAP-02`, aanvulling).
- Conclusie: `pp-playtesters` geeft in Authentik op zichzelf geen toegang tot Jellyfin of de kaart. Toegang komt enkel uit `pp-media-users` en `pp-map-viewers`.

## 6. Sessies en intrekken

| Situatie | Gedrag | Bewijs |
| --- | --- | --- |
| Authentik of outpost valt uit | `admin` en `map` geven `500` na circa 30 s (fail-closed); nieuwe Jellyfin-login mislukt; `join` blijft `200` | `FAIL-01` |
| Bestaande Jellyfin-sessie tijdens de uitval | blijft werken: Jellyfin controleert zijn eigen token | `FAIL-01` |
| Gebruiker offboarden | Authentik-groepen, Tailscale-groep en whitelist-vermelding zijn drie aparte handelingen; na intrekken keert de beginstand terug | `IAM-06` |
| Gedeactiveerde gebruiker met lopende Jellyfin-sessie | sessie loopt door tot ze verloopt of in Jellyfin wordt ingetrokken | `FAIL-01`, `enrollment-lifecycle.md` |

## 7. Afbakening

- Een IT-beheerder zonder TOTP-apparaat is niet apart getest ⏳ (`IAM-01`).
- Het lokale Jellyfin-wachtwoord van `hengda` en Quick Connect blijven bestaan naast SSO (R21 ⏳).
- Het label `pp-itadmin` in Authentik geeft geen SSH- of Proxmox-rechten; die lopen enkel via de sleutel en de hostfirewall.
- Er is geen automatische koppeling tussen Authentik, Tailscale en whitelist (⏳ niet gebouwd).
