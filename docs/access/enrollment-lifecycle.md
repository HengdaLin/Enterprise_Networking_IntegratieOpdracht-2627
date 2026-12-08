# Enrollment en lifecycle

**Laatst bijgewerkt:** 07-12-2026
**Tests:** `IAM-03`, `IAM-04`, `IAM-05`, `IAM-06` in `docs/testing/acceptance-tests.md`.

## 1. Groepen

| Groep | Doel | Geeft toegang tot |
|---|---|---|
| `pp-pending-players` | nieuw ingeschreven kandidaat, nog niet goedgekeurd | niets (`IAM-05`) |
| `pp-playtesters` | goedgekeurde Minecraft-playtester | op zichzelf geen Jellyfin of kaart; Minecraft-netwerktoegang hangt af van Tailscale en whitelist |
| `pp-media-users` | Jellyfin-gebruiker | Jellyfin via OIDC |
| `pp-map-viewers` | wereldkaart | `map.pixelpeak.test` via forward auth |
| `pp-it-admins` | beheerder | Authentik-beheer, `admin.pixelpeak.test` |

Toegang per toepassing wordt bepaald door de bindings op het tabblad **Policy / Group / User Bindings** van de Authentik-toepassing. Het veld "Group" bij de toepassing is enkel een label op het dashboard.

## 2. Enrollmentflow

1. De kandidaat leest op `join.pixelpeak.test` hoe toegang wordt aangevraagd. De pagina bevat geen formulier, token of wachtwoord.
2. Een IT-beheerder maakt in Authentik een persoonlijke, tijdsgebonden uitnodiging aan (**Directory → Invitations**).
3. De kandidaat registreert via de Authentik-enrollmentflow met die uitnodiging.
4. Het account komt automatisch in `pp-pending-players` (`IAM-03`).
5. Een ongeldige of verlopen uitnodiging wordt geweigerd (`IAM-04`).
6. Een IT-beheerder beoordeelt de aanvraag en kent de nodige groepen toe (§3).

De uitnodigingslink en het token staan niet in Git, niet op de publieke pagina en niet in screenshots.

## 3. Toestandsketen

```text
uitgenodigd -> pending -> goedgekeurde groep(en) -> gedeactiveerd
```

| Overgang | Wie voert ze uit | Verwacht audit-event | Toegang vóór | Toegang na |
|---|---|---|---|---|
| uitgenodigd → pending | kandidaat, met geldige uitnodiging | ✅ `invitation_used` → `model_deleted` (uitnodiging, enkelvoudig gebruik) → `model_created` (user) → `model_updated` (user, 2×) → `user_write` → `login`; gezien op 07-12-2026 tussen 17:11 en 17:12 UTC voor `pp-newplayer` (Authentik **Events → Logs**) | geen account | account in `pp-pending-players`, nergens toegang (`IAM-03`, `IAM-05`) |
| pending → goedgekeurd | IT-beheerder | ✅ `model_updated` op groep `pp-playtesters` en op groep `pp-pending-players`; gezien op 07-12-2026 om 21:36 UTC (22:36 Brussel) | `pp-pending-players`: geen Jellyfin, kaart, beheer; geen Minecraft | gekozen groep(en), bv. `pp-playtesters` (`IAM-06`) |
| goedgekeurd → terug naar pending (offboarding, groepsdeel) | IT-beheerder | ✅ `model_updated` op groep `pp-pending-players` en op groep `pp-playtesters`; gezien op 07-12-2026 om 21:49 UTC (22:49 Brussel) | goedgekeurde groep(en) | `pp-pending-players` (`IAM-06`) |
| pending of goedgekeurd → gedeactiveerd | IT-beheerder | ⏳ niet getest | account actief | account uitgeschakeld ⏳ **niet getest** |

## 4. Goedkeuren: wat de beheerder zelf moet doen

Authentik-groepen geven **geen** Minecraft-netwerktoegang. Goedkeuren is daarom handwerk in drie losse systemen, in willekeurige volgorde:

| Systeem | Handeling | Bewijs |
|---|---|---|
| Authentik | **Directory → Users → *gebruiker* → Groups**: `pp-playtesters` toevoegen, `pp-pending-players` verwijderen | `IAM-06` |
| Tailscale | **Access controls → Definitions → `group:minecraft`**: het account van de speler toevoegen | `IAM-06` |
| Minecraft-whitelist (`game01`) | naam toevoegen aan `MC_WHITELIST` in `~/minecraft/.env`, dan `docker compose up -d --force-recreate` | `IAM-06` |

Een Authentik-account heeft geen Tailscale-identiteit. De speler heeft een eigen tailnetaccount nodig, dat de beheerder aan `group:minecraft` koppelt.

## 5. Offboarden

| Systeem | Handeling |
|---|---|
| Authentik | goedgekeurde groepen verwijderen (terug naar `pp-pending-players`) |
| Tailscale | account uit `group:minecraft` halen |
| Minecraft-whitelist | naam uit `MC_WHITELIST` halen **en** uit `/data/whitelist.json` verwijderen (`jq`), daarna de container opnieuw aanmaken |

De whitelistingreep is extra nodig omdat de image `MC_WHITELIST` alleen **samenvoegt** met het bestaande bestand en nooit iets verwijdert. Er is geen RCON en geen consolepipe, bewust.

## 6. Afbakening

- Het effect op de verbinding (bereikt het account `game01:25565` wel of niet) is niet in `IAM-06` gemeten; dat hoort bij `MC-01`.
- Na een goedkeuring in de whitelist werd het extra item pas zichtbaar na een bijkomende herstart. De oorzaak van die vertraging is niet vastgesteld.
- ⏳ Gedeactiveerde accounts en het beëindigen van bestaande sessies (Authentik en Jellyfin) zijn niet getest.
- De audit-eventnamen zijn gezien in Authentik **Events → Logs** (07-12-2026): `invitation_used`, `model_deleted` (verbruikte uitnodiging), `model_created`, `user_write`, `login` en `model_updated` op de groepen. Een `model_updated` toont de groep maar niet welke gebruiker erin is gezet; die koppeling volgt uit de testopzet van `IAM-06` en de tijden.
- Er zijn 5 `system_exception`-events (`'NoneType' object has no attribute 'email'`, 06-12-2026 tussen 22:53 en 23:00 UTC), allemaal vóór het eerste `password_set` van `akadmin`, tijdens de eerste setup. Sindsdien kwamen er geen meer bij. De precieze oorzaak is niet onderzocht (⏳).






