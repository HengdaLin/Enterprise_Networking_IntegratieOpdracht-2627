# Tailscale-policy

**Laatst bijgewerkt:** 08-12-2026
**Bron van waarheid:** `docs/network/tailscale-policy.hujson` (op de e-mailadressen na identiek aan wat in de console staat). Besluit: `docs/architecture/decisions/0004-tailscale-policy-default-deny-met-tags.md`.

## 1. Tags en groepen

| Tag | VM | Eigenaar van de tag |
|---|---|---|
| `tag:edge` | `edge01` | `autogroup:admin` |
| `tag:media` | `media01` | `autogroup:admin` |
| `tag:game` | `game01` | `autogroup:admin` |

| Groep | Doel | Leden |
|---|---|---|
| `group:minecraft` | Minecraft-playtesters met netwerktoegang tot `game01:25565` | testidentiteit (tweede account); lidmaatschap wordt toegekend en ingetrokken via **Users → Edit group membership** |

## 2. Toegang (grants)

| Bron | Bestemming | Poorten | Reden |
|---|---|---|---|
| `autogroup:admin` | `tag:edge`, `tag:media`, `tag:game` | TCP 22 | beheer via SSH |
| `group:minecraft` | `tag:game` | TCP 25565 | enige functionele gebruikersregel voor Minecraft (opdracht §6.4); de Minecraft-whitelist blijft een tweede controle |
| `autogroup:member` | `tag:edge` | TCP en UDP 53, TCP 80 | interne DNS en Traefik; geen applicatierechten: wie Jellyfin of de kaart mag gebruiken, beslist Authentik |

Al het andere is geweigerd. Tags kunnen elkaar niet bereiken (zie meting 7 en 8 in `docs/operations/installation-runbook.md` §15.4).

## 3. Tests in de policy

De `tests` in het bestand lopen bij elke opslag en bewaken onder meer: de beheerder bereikt poort 22 op de drie tags, maar niet `media01:8096` of `game01:25565`; geen enkele tag bereikt een andere tag op SSH.

## 4. Wijzigingsprocedure

1. Wijzig eerst het hujson-bestand in de repo en plak het in de console (JSON editor).
2. Sla op; de tests moeten slagen.
3. Doe een real-trafficmeting (zie runbook §15.4) en noteer het resultaat.
4. Pas op de VM ook `nftables` aan als er een nieuwe poort nodig is (twee lagen, runbook §15.3).

## 5. Stand en open punten

- ✅ Grants voor gewone tailnetgebruikers naar `edge01` (DNS en Traefik): zie §2 (`DNS-01`, `VPN-01`).
- ✅ Split DNS voor `pixelpeak.test` (`DNS-01`, runbook §17).
- Rollen als media-user, playtester en map-viewer worden niet in Tailscale onderscheiden maar in Authentik (groepen en bindings, `docs/access/identity-access-matrix.md`). De Tailscale-testidentiteit is één tweede account (Member) dat in en uit `group:minecraft` wordt gezet.
- ✅ Laptop `100.68.211.65` is sinds 08-12-2026 toegevoegd aan de hostfirewall-regel op `tailscale0` van `edge01` (zie `docs/operations/management-policy.md`). ⏳ Op `media01` en `game01` nog niet.