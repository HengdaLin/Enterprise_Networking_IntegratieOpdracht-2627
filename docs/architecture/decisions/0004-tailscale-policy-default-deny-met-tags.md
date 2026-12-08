# 0004: Tailscale-policy met standaard weigeren en tags per VM-rol

**Status:** aanvaard (06-12-2026)

## Context
De standaardpolicy van Tailscale laat alles toe tussen alle nodes. Voor PixelPeak horen `edge01`, `media01` en `game01` verschillende rollen te hebben (zie `docs/network/zones-access-matrix.md`).

## Besluit
- Elke VM krijgt een tag per rol: `tag:edge`, `tag:media`, `tag:game`.
- De policy begint op "niets toegelaten". Enkel `autogroup:admin` mag TCP 22 naar de drie tags. Per dienst komen later extra grants bij.
- Policytests in het bestand bewaken dat verboden verkeer verboden blijft.
- De hostfirewall op de VM blijft een tweede, onafhankelijke laag.
- Tailscale SSH staat uit; beheer loopt via het gehardende OpenSSH.

## Gevolgen
- Een fout in één laag geeft niet automatisch toegang.
- Elke nieuwe dienst vraagt een grant én een nftables-regel.
- Gratis plan: één gebruiker. Voor de tests is een tweede gewoon tailnetaccount gebruikt (`IAM-06`); verdere rollen zijn beperkt getest.

## Alternatieven
- Allow-all laten staan: eenvoudiger, maar geen least privilege.
- Tailscale SSH gebruiken: handig, maar dan omzeil ik mijn eigen SSH-hardening (§10).