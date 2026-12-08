# 0006 – Authentik op `media01` met de ingebouwde outpost

**Datum:** besluit en uitvoering 07-12-2026, genoteerd 08-12-2026
**Status:** aanvaard

## Context

De opdracht plaatst Authentik (server, worker, PostgreSQL) op `media01` (§5.1). Traefik moet voor de routes `admin` en `map` per aanvraag een beslissing van Authentik krijgen (forward auth, §6.5, §6.9, §6.10). Daarvoor bestaat een outpost: een aparte container of de ingebouwde outpost in de Authentik-server.

## Besluit

- Authentik 2026.11.0 op `media01`, met CPU- en geheugenlimieten, zonder Docker-socket.
- Forward auth via de **ingebouwde outpost** (proxyprovider, single application per route). Traefik roept `http://10.20.27.182:9000/outpost.goauthentik.io/auth/traefik` aan.
- Poort 9000 is in de `forward`-keten van `media01` enkel bereikbaar vanaf `edge01`.
- Toegang per applicatie via bindings op groepen (`pp-map-viewers`, `pp-it-admins`, `pp-media-users`). Het veld *Group* van de applicatie is enkel een label.
- De outpostpaden hebben een eigen router met hogere prioriteit (100) dan de gewone routes.
- Fail closed: kan Authentik de beslissing niet geven, dan geeft Traefik geen inhoud door.

## Waarom

- Plaatsing volgt de opdracht en houdt de identiteit samen met de mediadiensten binnen het RAM-budget van `media01`.
- Een aparte outpostcontainer is een extra container met eigen configuratie en geheugen; de ingebouwde outpost volstaat voor twee beschermde routes (eigen afweging; het geheugengebruik onder belasting is gemeten in `PVE-01`).
- Autorisatie in Authentik (bindings) in plaats van in de applicaties houdt de beslissing op één plek.

## Alternatieven

- Aparte outpostcontainer: meer isolatie van het beslispunt, maar extra onderhoud en geheugen.
- Aparte identiteits-VM: valt buiten het resourcebudget en de opdracht.
- Per applicatie eigen login: meerdere wachtwoord- en MFA-plekken, geen centrale lifecycle.

## Gevolgen en risico's

- Authentik is één enkel punt van uitval (R02). `FAIL-01` (08-12-2026): `admin` en `map` geven na circa 30 s een `500` zonder inhoud, `join` blijft `200`, nieuwe Jellyfin-logins mislukken. Bestaande Jellyfin-sessies blijven werken.
- De 30 s time-out van de forward-auth-aanroep is veilig maar traag ⏳ (kortere time-out mogelijk).
- Wie de beheerbasis van Authentik verliest, verliest alle logins: back-up van de Authentik-database is gepland ⏳.
- De eerste bezoeker van de setup-flow wordt `akadmin`: de firewall moet dus vóór de eerste start actief zijn (zo uitgevoerd).
- Bewijs: `IAM-01`, `IAM-02`, `MAP-01` t/m `MAP-03`, `FAIL-01`, `docs/access/identity-access-matrix.md`.
