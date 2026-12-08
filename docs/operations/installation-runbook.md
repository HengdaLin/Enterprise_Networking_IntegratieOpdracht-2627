# Installation Runbook – VM's, baseline en Docker (Proxmox)

**Project:** PixelPeak Studios, Enterprise Networking (hoofdstuk 11), groep 9
**Uitvoerder:** Hengda Lin (individuele uitvoering met toestemming van de docent)
**Laatst bijgewerkt:** 08-12-2026

**Doel:** drie Debian 13-VM's (`edge01`, `media01`, `game01`) opbouwen op de Proxmox-host (`10.20.27.9`), met vaste IP-adressen binnen het groepsblok `10.20.27.180`–`10.20.27.189`, labmasker `/16`, SSH-sleutelbeheer en Docker Engine met Compose v2.

## 1. Status

| Onderdeel | Status | Bewijs |
| --- | --- | --- |
| Proxmox-host en `vmbr0` gecontroleerd | ✅ klaar | Summary-screenshot 29-11-2026 |
| VM's `edge01`, `media01`, `game01` aangemaakt | ✅ klaar | zie §2 en `proxmox/vm-inventory.md` |
| Debian 13 geïnstalleerd, statisch `/16`-IP ingesteld | ✅ klaar | `/etc/network/interfaces` (§5) |
| `sudo`-gebruiker, SSH-sleutels (700/600), updates, tijdsynchronisatie | ✅ klaar | §6–§8 |
| Docker Engine geïnstalleerd, `hello-world` slaagt | ✅ klaar | §9 |
| `docker compose version` gecontroleerd op alle VM's | ✅ klaar (v5.8.1) | §9 |
| Tijdelijk DHCP-adres en `dhcpcd` verdwenen na herstart | ✅ klaar | §5.3 |
| DNS blijft werken na herstart (statische `resolv.conf`) | ✅ klaar | §5.4 |
| Listenerinventaris ná Docker en na herstart | ✅ klaar | §11 |
| Adresconflictcontrole (`arping`) uitgevoerd | ✅ klaar (06-12-2026, zie beperking in `ip-plan.md`) | `docs/network/ip-plan.md` §5 |
| Proxmox-host: masker, thin provisioning, `zpool list`, ISO losgekoppeld | ✅ klaar (04/05-12-2026); ballooning in de GUI bevestigen ⏳ | `docs/architecture/resource-budget.md` |
| SSH: wachtwoordlogin uit, negatieve test uitgevoerd | ✅ klaar (06-12-2026) | §10 |
| Hostfirewall nftables (`INPUT`) actief op alle VM's | ✅ klaar (06-12-2026); regels blijven na herstart op alle drie (§15.5) | §13 |
| Tailscale-baseline: tags, minimale policy, SSH via `tailscale0` | ✅ klaar (06-12-2026) | §15 |
| Minecraft op `game01`, `group:minecraft`, Split DNS | ✅ klaar (`VPN-02`, `VPN-03`, `MC-01`, `MC-02`, `DNS-01`) | §16, §17 |
| Jellyfin, Traefik en poortbeperking | ✅ klaar (`PRX-01` t/m `PRX-03`) | §18, §19 |
| Authentik, forward auth, uitnodigingspagina, adminapp, wereldkaart, lifecycle | ✅ klaar (`IAM-01` t/m `IAM-06`, `WEB-01`, `WEB-02`, `MAP-01` t/m `MAP-03`, `JEL-01`, `JEL-02`) | §18.5, §20, §21 |
| Uitval van Authentik, resourcemeting en herstart van de drie VM's | ✅ `FAIL-01` en `PVE-01` `PASS` (08-12-2026) | `docs/testing/acceptance-tests.md` |
| Proxmox-host vanaf het lab bereikbaar (poorten 22 en 8006) | ❌ `SEC-01` `FAIL`, issue #1, nog geen besluit over de Proxmox-firewall | R06, F21b |


## 2. Specificaties

Alle VM's hangen aan de bestaande bridge `vmbr0` (geen extra bridge of VLAN), met VirtIO-netwerkkaart (`ens18` in de VM), labmasker `/16` (`255.255.0.0`), gateway `10.20.0.1` en DNS `10.20.0.1`.

| Eigenschap | `edge01` | `media01` | `game01` |
| --- | --- | --- | --- |
| VM ID | 100 | 101 | 102 |
| Rol | filtering, Tailscale, DNS, Traefik | Tailscale, Jellyfin, Authentik, PostgreSQL, adminapp, join-page | Tailscale, Minecraft Java, wereldkaartservice |
| Vast IP-adres | `10.20.27.181` | `10.20.27.182` | `10.20.27.183` |
| vCPU | 1 | 2 | 2 |
| Geheugen | 1536 MiB | 5632 MiB | 3584 MiB |
| Schijf (`local-zfs`) | 10 GiB | 28 GiB | 12 GiB |
| MAC-adres | `bc:24:11:21:f4:a9` | `bc:24:11:5a:c6:98` | `bc:24:11:f1:09:99` |
| OS | Debian 13 (`trixie`), geen desktop | idem | idem |

Installatiemedium: `debian-13.2.0-amd64-DVD-1.iso`. Na installatie en `apt update` meldt `/etc/debian_version` **13.8** (gemeten op alle drie de VM's), kernel `6.12.118+deb13-amd64`.

Resourcebudget en metingen: zie `docs/architecture/resource-budget.md`.

## 3. VM's aanmaken in Proxmox

Per VM via **Create VM** op node `EnterpriseNetworking`:

- **General:** VM ID en naam volgens §2, *Add to HA* uitgevinkt (single-node, geen cluster).
- **OS:** de Debian 13-DVD-ISO, type Linux.
- **System:** standaardinstellingen (VirtIO SCSI single).
- **Disks:** grootte volgens §2 op `local-zfs`.
- **CPU en geheugen:** volgens §2.
- **Network:** bridge `vmbr0`, model VirtIO.

## 4. Debian 13 installeren

1. Start de VM, kies **Install** in de console.
2. Taal, toetsenbord, tijdzone `Europe/Brussels`, hostname (`edge01`, `media01` of `game01`).
3. Maak een niet-root gebruiker (`hengda`) aan.
4. **Use a network mirror?** → *Yes*. Wie dit overslaat, houdt een `cdrom:`-bron in APT (zie §6).
5. Software: alleen *SSH server* en *standard system utilities* (geen desktop, geen webserver).
6. GRUB installeren, daarna de ISO ontkoppelen in Proxmox.
7. **Netwerk:** kies bij de installatie **handmatig** configureren. Bij automatisch blijft de VM op DHCP staan (zie §5).

## 5. Statisch IP instellen

### 5.1 Waarom achteraf

Tijdens de installatie bleef het netwerk op DHCP staan. Het vaste adres is daarom achteraf via de Proxmox-console ingesteld.

### 5.2 Stappen

```bash
ip -br addr; ip route; cat /etc/resolv.conf
cp /etc/network/interfaces /etc/network/interfaces.bak
nano /etc/network/interfaces
```

Resultaat in `/etc/network/interfaces` (hier `edge01`; `media01` gebruikt `.182`, `game01` `.183`):

```text
source /etc/network/interfaces.d/*

auto lo
iface lo inet loopback

allow-hotplug ens18
iface ens18 inet static
        address 10.20.27.181
        netmask 255.255.0.0
        gateway 10.20.0.1
        dns-nameservers 10.20.0.1
```

Activeren (als root, want `systemctl restart networking` als gewone gebruiker geeft *Access denied*):

```bash
su -
systemctl restart networking
ip -br addr
ping -c 2 10.20.0.1
```

### 5.3 Bevinding: DHCP-client blijft actief (opgelost)

Na `systemctl restart networking` toonde `ip a` enkel het vaste adres. Later bleek op alle drie de VM's weer een **tweede, dynamisch adres buiten het groepsblok** op `ens18` te staan, en draaiden er nog `dhcpcd`-processen:

| VM | Vast adres | Ongewenst DHCP-adres |
| --- | --- | --- |
| `edge01` | `10.20.27.181` | `10.20.200.153` |
| `media01` | `10.20.27.182` | `10.20.230.16` |
| `game01` | `10.20.27.183` | `10.20.229.52` |

Oorzaak: de `dhcpcd`-processen zijn gestart tijdens de opstart met de oude DHCP-configuratie en worden door `restart networking` niet gestopt (bevestigd door de herstart, zie resultaat). §5.2 van de opdracht vereist dat alle adressen binnen het groepsblok blijven.

Controle na een volledige herstart van elke VM (`sudo reboot`, apart uitvoeren):

```bash
ip -br addr             # verwacht: enkel het vaste /16-adres op ens18
pgrep -a dhcpcd         # verwacht: geen uitvoer
sudo ss -tulnp          # verwacht: geen UDP 68/546 meer
cat /etc/resolv.conf    # verwacht: nameserver 10.20.0.1
ping -c 2 deb.debian.org
```

**Resultaat (30-11-2026, na een volledige herstart van `edge01`, `media01` en `game01`):** op alle drie de VM's staat enkel het vaste `/16`-adres op `ens18`, `pgrep -a dhcpcd` geeft geen uitvoer en `/etc/network/interfaces.d/` is leeg. Een herstart van de dienst `networking` volstond dus niet, een volledige herstart van de VM wel.

### 5.4 Bevinding: DNS verdween samen met de DHCP-client

Na het verdwijnen van `dhcpcd` bevatte `/etc/resolv.conf` enkel commentaar (*"Generated by dhcpcd"*) en geen `nameserver`. `ping deb.debian.org` gaf *"Temporary failure in name resolution"* op alle drie de VM's. De regel `dns-nameservers 10.20.0.1` in `/etc/network/interfaces` heeft hier geen effect, omdat het pakket `resolvconf` niet is geïnstalleerd.

Oplossing, op elke VM:

```bash
echo "nameserver 10.20.0.1" | sudo tee /etc/resolv.conf
cat /etc/resolv.conf
ping -c 2 deb.debian.org
```

Keuze: een statisch `/etc/resolv.conf` in plaats van het pakket `resolvconf`, omdat de VM's maar één DNS-server nodig hebben.

**Controle na een tweede herstart (30-11-2026):** op alle drie de VM's bevat `/etc/resolv.conf` nog `nameserver 10.20.0.1`, staat enkel het vaste adres op `ens18` en slaagt `ping -c 2 deb.debian.org` zonder packet loss.

## 6. APT-bronnen, updates en tijd

Een VM die zonder netwerkmirror is geïnstalleerd, heeft een `deb cdrom:`-regel in `/etc/apt/sources.list`. Dan faalt `apt update` met *"does not have a Release file"*. Op `game01` is die regel uitgecommentarieerd:

```bash
sudo sed -i '/^deb cdrom:/s/^/# /' /etc/apt/sources.list
sudo apt update && sudo apt upgrade -y
```

Gebruikte bronnen na correctie: `deb.debian.org` (`trixie`, `trixie-updates`) en `security.debian.org` (`trixie-security`).

Tijdcontrole (`timedatectl`): tijdzone `Europe/Brussels`, `System clock synchronized: yes`, `NTP service: active`.

## 7. Beheergebruiker en `sudo`

Op `game01` was `sudo` niet geïnstalleerd en gaf `usermod` *command not found* als gewone gebruiker. Oplossing, uitgevoerd als root (`su -`):

```bash
apt install -y sudo
usermod -aG sudo hengda
id hengda
```

## 8. SSH-sleutels

Per VM, als `hengda`:

```bash
mkdir -p /home/hengda/.ssh
nano /home/hengda/.ssh/authorized_keys       # publieke sleutels van werkstation en laptop
chown -R hengda:hengda /home/hengda/.ssh
chmod 700 /home/hengda/.ssh
chmod 600 /home/hengda/.ssh/authorized_keys
ls -ld /home/hengda/.ssh /home/hengda/.ssh/authorized_keys
```

Geverifieerd: `drwx------` op `.ssh` en `-rw-------` op `authorized_keys`, eigenaar `hengda:hengda`. Inloggen met sleutel vanaf het werkstation werkt zonder wachtwoord.

Let op: `/usr/sbin/sshd -t` werkt alleen als root. Als gewone gebruiker meldt het *"no hostkeys available"*.

## 9. Docker Engine en Docker Compose v2

Per VM, via de officiële Docker-repository voor Debian:

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/debian $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker hengda
```

Geïnstalleerde pakketten (uit de installatielog): `docker-ce` en `docker-ce-cli` 5:29.10.1, `containerd.io` 2.4.2, `docker-buildx-plugin` 0.39.1, `docker-compose-plugin` 5.8.1 (alle `~debian.13~trixie`).

Na `usermod` moet je **uitloggen en opnieuw inloggen**. Zonder dat geeft `docker run` *"permission denied … /var/run/docker.sock"*.

Verificatie:

```bash
docker --version
docker compose version
docker run --rm hello-world
systemctl is-active docker    # verwacht: active
```

Resultaat op `edge01`, `media01` en `game01`: `docker --version` meldt 29.10.1 (build c48360f) en `docker compose version` meldt v5.8.1. `hello-world` en `systemctl is-active docker` slagen. Op elke VM verschijnt de standaardbridge `docker0` (`172.17.0.1/16`, status DOWN), die niet overlapt met `10.20.0.0/16`.

Beveiligingsnota: lidmaatschap van de groep `docker` geeft effectief root-rechten op de VM. Dit hoort in `docs/testing/risk-register.md`.

## 10. SSH-hardening (mijlpaal 4)

Uitgevoerd op 06-12-2026 op `edge01`, `media01` en `game01`. Voor de wijziging is per VM een snapshot `baseline-docker` genomen (terugvaloptie naast de Proxmox-console).

Vooraf bewezen dat sleutellogin werkt (vanaf het werkstation, per VM):

```powershell
ssh -o PreferredAuthentications=publickey -o PasswordAuthentication=no -v hengda@10.20.27.181 "echo sleutel-ok"
# verwacht: Authenticated to ... using "publickey" en sleutel-ok
```

Uitgangssituatie (`sudo sshd -T` op `edge01`): `passwordauthentication yes`, `permitrootlogin without-password`, `x11forwarding yes`, `maxauthtries 6`, geen `allowusers`.

Configuratie (met een tweede sessie open als vangnet):

```bash
sudo tee /etc/ssh/sshd_config.d/10-hardening.conf > /dev/null <<'EOF'
# Mijlpaal 4: SSH-hardening
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
X11Forwarding no
MaxAuthTries 3
LoginGraceTime 30
AllowUsers hengda
EOF
sudo sshd -t && echo "syntax-ok"
sudo systemctl reload ssh && systemctl is-active ssh
```

Tests vanaf het werkstation (nieuwe terminal):

```powershell
ssh -o PreferredAuthentications=publickey -o PasswordAuthentication=no hengda@10.20.27.181 "echo sleutel-ok"   # verwacht: sleutel-ok
ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no hengda@10.20.27.181 "echo mag-niet"        # verwacht: Permission denied (publickey)
ssh -o PreferredAuthentications=publickey root@10.20.27.181 "echo mag-niet"                                  # verwacht: Permission denied (publickey)
```

**Resultaat (06-12-2026):** op `.181`, `.182` en `.183` slaagt de sleutellogin en geven wachtwoordlogin en root-login `Permission denied (publickey)`; `ssh` blijft `active`.

**Nog niet getest:** SSH vanaf een tweede, niet-geautoriseerde identiteit en via Tailscale (⏳ `SEC-02`, `VPN-04`). `AllowUsers` bevat voorlopig enkel `hengda`.

## 11. Listenerinventaris

Gemeten op 30-11-2026 om ±22:03, vóór de Docker-installatie (`ss -tulnp`):

| VM | Poort | Doel |
| --- | --- | --- |
| alle drie | `tcp 0.0.0.0:22` en `[::]:22` | SSH |
| `edge01` | `udp 10.20.200.153:68`, `udp6 [fe80::…]:546` | DHCP-client (zie §5.3) |
| `media01` | `udp 10.20.230.16:68`, `udp6 [fe80::…]:546` | DHCP-client (zie §5.3) |
| `game01` | `udp 10.20.229.52:68`, `udp6 [fe80::…]:546` | DHCP-client (zie §5.3) |

Gemeten op 30-11-2026 ná de Docker-installatie en ná het verwijderen van de DHCP-client (volledige herstart, `sudo ss -tulnp`):

| VM | Poort | Proces |
| --- | --- | --- |
| alle drie | `tcp 0.0.0.0:22` en `[::]:22` | `sshd` |

De UDP-poorten 68 en 546 zijn verdwenen. Docker opent zonder gepubliceerde containerpoorten niets extra.

## 12. Controlelijst baseline

| Controle | `edge01` | `media01` | `game01` |
| --- | --- | --- | --- |
| Hostname correct | ✅ | ✅ | ✅ |
| Vast `/16`-adres in `interfaces` | ✅ | ✅ | ✅ |
| Alleen vast adres actief na herstart | ✅ | ✅ | ✅ |
| DNS na herstart (`nameserver 10.20.0.1`, ping naar `deb.debian.org`) | ✅ | ✅ | ✅ |
| Ping naar gateway `10.20.0.1` en onderling (0 % packet loss) | ✅ | ✅ | ✅ |
| Sleutellogin en `sudo` werken | ✅ | ✅ | ✅ |
| Tijd gesynchroniseerd (`Europe/Brussels`) | ✅ | ✅ | ✅ |
| Debian 13.8 (`/etc/debian_version`) | ✅ | ✅ | ✅ |
| Updates uitgevoerd | ✅ | ✅ | ✅ |
| Docker actief, `hello-world` | ✅ | ✅ | ✅ |
| `docker compose version` (v5.8.1) | ✅ | ✅ | ✅ |
| Alleen SSH luistert na herstart | ✅ | ✅ | ✅ |
| SSH wachtwoordlogin uit | ✅ | ✅ | ✅ |

## 13. Hostfirewall (nftables, `INPUT`)

Uitgevoerd op 06-12-2026 op `edge01`, `media01` en `game01`; configuratie in `edge01/firewall/nftables.conf`, `media01/firewall/nftables.conf` en `game01/firewall/nftables.conf`. Besluit: `docs/architecture/decisions/0003-nftables-als-hostfirewall.md`.

Werkwijze per VM (met een open SSH-sessie en een rollback-timer als vangnet):

```bash
sudo cp /etc/nftables.conf /etc/nftables.conf.bak
# regelset schrijven naar /etc/nftables.conf (zie de bestanden in de repository)
sudo nft -c -f /etc/nftables.conf && echo "syntax-ok"
sudo systemd-run --on-active=300 --unit=nft-rollback /usr/sbin/nft delete table inet pixelpeak
sudo nft -f /etc/nftables.conf && echo "toegepast"
# testen (positief en negatief), daarna bevestigen:
sudo systemctl stop nft-rollback.timer
sudo systemctl enable nftables
```

Let op: nooit `flush ruleset` gebruiken; dat wist de tabellen van Docker.

**Resultaat (06-12-2026):** SSH met sleutel vanaf `10.21.2.100` slaagt op alle drie; TCP 22 vanaf een andere VM is geweigerd terwijl ping slaagt (positieve controle); de geweigerde `SYN` staat in het kernellog. Na een volledige herstart van `edge01` blijven de regels, `docker` en `ssh` actief en bestaan de Docker-tabellen en `DOCKER-USER` nog.

**Later aangevuld:** de `forward`-regels voor de backendpoorten 8096, 9000, 8080, 8081 en 8082 (alleen vanaf `edge01`) staan in §18–§21 en zijn bewezen met `PRX-02`, `PRX-03`, `WEB-02` en `MAP-03`. De herstartproef van de drie VM's is uitgevoerd onder `PVE-01` (08-12-2026, `PASS`). **Nog niet gedaan (⏳):** IPv6-SSH testen; weigerlogs op `media01` en `game01` bekijken.


## 14. Volgende stappen

1. Proxmox: ballooning in de GUI bevestigen en de repositories regelen (enterprise-repository uit, no-subscription aan) ⏳.
2. Snapshots `baseline-docker` (genomen op 06-12-2026) na afloop van de tests opruimen; maximaal één snapshot per VM ⏳.
3. Geen wekelijkse tags bijgehouden; één release `v1.0-indiening` vlak voor de indiening ⏳ (zie `docs/process/procesdossier.md` §1).
4. Uitgevoerd: firewall per dienst uitgebreid (§18–§21) en de negatieve tests `SEC-02`, `PRX-02`, `PRX-03` (`PASS`) en `SEC-01` (`FAIL`, issue #1) uitgevoerd. Open: een besluit over de Proxmox-firewall ⏳.

## 15. Tailscale-baseline (mijlpaal 5)

**Status:** uitgevoerd en getest op 06-12-2026. Wat nog niet bewezen is, staat als ⏳ in §15.5.

### 15.1 Resultaat

| VM | Tag | Tailnetadres |
|---|---|---|
| `edge01` | `tag:edge` | `100.99.30.35` |
| `media01` | `tag:media` | `100.96.132.20` |
| `game01` | `tag:game` | `100.85.34.87` |

Tailnet: `tail1fdff0.ts.net` (gratis plan, één gebruiker). Het beheertoestel (mijn pc, geen tag) heeft `100.124.14.97`. Tailscale 1.106.4 uit de officiële Debian-repo (`trixie`).

### 15.2 Uitvoering

1. In de Tailscale-policy eerst `tagOwners` voor de drie tags aangemaakt (bestand: `docs/network/tailscale-policy.hujson`).
2. Op elke VM de repo toegevoegd en het pakket geïnstalleerd:

```bash
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.noarmor.gpg | sudo tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.tailscale-keyring.list | sudo tee /etc/apt/sources.list.d/tailscale.list
sudo apt-get update && sudo apt-get install -y tailscale
```

3. Interactief gekoppeld, zonder auth-key (geen geheim in shellgeschiedenis of repo):

```bash
sudo tailscale up --hostname=<vm> --advertise-tags=tag:<rol> --accept-dns=false --ssh=false
```

- `--accept-dns=false`: Tailscale blijft van `/etc/resolv.conf` af (Split DNS volgt in mijlpaal 6, zie ADR 0002).
- `--ssh=false`: ik gebruik mijn eigen gehardende OpenSSH (§10); Tailscale SSH is niet in gebruik en het SSH-blok is uit de policy verwijderd.

4. De standaardpolicy (alles naar alles) vervangen door de baselinepolicy uit `tailscale-policy.hujson`.
5. Hostfirewall uitgebreid (`edge01|media01|game01/firewall/nftables.conf`) met één regel, geactiveerd met de rollbacktimer uit §13:

```
iifname "tailscale0" ip saddr 100.124.14.97 tcp dport 22 accept
```

### 15.3 Ontwerp (twee lagen)

| Laag | Wat | Beslist |
|---|---|---|
| Tailscale-policy | `autogroup:admin` → tags, enkel TCP 22 | wie de VM überhaupt ziet en bereikt |
| `nftables` op de VM | SSH via `tailscale0` enkel vanaf `100.124.14.97` | wat de VM zelf toelaat |

Beide moeten toestaan. VM-naar-VM-regels staan er bewust nog niet in; ze komen per dienst (zie `docs/network/zones-access-matrix.md`). Besluit: ADR 0004.

### 15.4 Metingen (06-12-2026)

| # | Meting | Resultaat |
|---|---|---|
| 1 | `tailscale version`, `systemctl is-active tailscaled` op de drie VM's | `1.106.4`, `active` |
| 2 | `tailscale status --json` (Tags) | `tag:edge`, `tag:media`, `tag:game` correct |
| 3 | `tailscale ping` tussen de VM's | eerst DERP (lhr/ams), daarna direct via `10.20.27.18x:41641` in 2 ms |
| 4 | `tailscale ping` pc → `edge01` | eerst DERP(ams), 119 en 33 ms; daarna direct via publiek adres `109.133.x.x:53785` in 14 ms |
| 5 | Met allow-all-policy: `ping` `media01` → `edge01` | OK (64,5 en 3,96 ms) |
| 6 | Zelfde policy: TCP 22 `media01` → `edge01` | geweigerd (timeout): `nftables` laat enkel `10.21.2.100` toe |
| 7 | Na baselinepolicy: `ping` `media01` → `edge01` | 100% loss |
| 8 | Na baselinepolicy: `tailscale ping edge01` vanaf `media01` | `no matching peer`: zonder grant is de peer onzichtbaar |
| 9 | Pc → `edge01:22` met policy toe, vóór de nft-regel | `TcpTestSucceeded: False` (hostfirewall) |
| 10 | Pc → `edge01:22`, na de nft-regel | `True`; `ssh hengda@100.99.30.35` geeft `edge01` |
| 11 | Zelfde SSH-test naar `media01` en `game01` via hun tailnetadres | geslaagd (`hostname` teruggekregen) |

Conclusie uit 5 t/m 8: de Tailscale-policy en de hostfirewall werken onafhankelijk van elkaar. Conclusie uit 9 en 10: beide lagen moeten openstaan voor toegang.

### 15.5 Nog te bewijzen (⏳)

- Rebootproef (06-12-2026): na een volledige herstart van `edge01`, `media01` en `game01` zijn `tailscaled` en `nftables` `active`, hebben de VM's hetzelfde tailnetadres terug (`100.99.30.35`, `100.96.132.20`, `100.85.34.87`) en staat de regel voor `tailscale0` nog in `inet pixelpeak` (`grep -c tailscale0` geeft 1 op alle drie).
- Key-expiry: in de console staat bij `edge01`, `media01` en `game01` "Expiry disabled" (06-12-2026).

![Tailscale-machines met tags en Expiry disabled](../screenshots/tailscale_machines.png)
- ⏳ Negatieve test met een tweede identiteit (geen `autogroup:admin`) → SSH geweigerd. Dat hoort bij `VPN-04` en `SEC-02`.
- ⏳ Split DNS (mijlpaal 6) en de VPN-policy per dienst.
- ⏳ `100.68.211.65` (laptop, gebruikersnode) toevoegen aan de `ip saddr`-regel op `tailscale0` voor de verdediging.

## 16. Minecraft op `game01` (mijlpaal 6)

**Status:** uitgevoerd en getest op 06-12-2026. Wat nog niet bewezen is, staat als ⏳ in §16.4.

### 16.1 Configuratie

Compose-bestand: `game01/compose.yml`; variabelen in `.env` op `game01` (niet in Git), voorbeeld in `.env.example`.

| Instelling | Waarde |
|---|---|
| Image | `itzg/minecraft-server:latest` (⏳ vastpinnen op digest), `TYPE=VANILLA` |
| Serverversie | `26.3` (vastgelegd in `.env` en als standaard in `compose.yml`) |
| Geheugen | Java-heap `2G`, containerlimiet `2560m` (2,5 GiB) |
| Spelers en afstand | `MAX_PLAYERS=5`, `VIEW_DISTANCE=8`, `SIMULATION_DISTANCE=6` |
| Beveiliging | `ONLINE_MODE=TRUE`, `ENABLE_WHITELIST` en `ENFORCE_WHITELIST` aan, `ENABLE_RCON=FALSE` |
| Poorten | `10.20.27.183:25565` (labadres) en `100.85.34.87:25565` (Tailscale), niet op `0.0.0.0` |
| Opslag | benoemd volume `mc-data` voor de wereld |

De EULA is aanvaard met `EULA=TRUE` in de Compose-file (na het lezen van https://aka.ms/MinecraftEULA).

### 16.2 Uitvoering

```bash
mkdir -p ~/minecraft && cd ~/minecraft      # compose.yml en .env hier plaatsen
docker compose config > /dev/null && echo "CONFIG OK"
docker compose up -d
```

Het `.env` (met `MC_VERSION`, `MC_WHITELIST`, `GAME_LAN_IP`, `GAME_TS_IP`) staat enkel op `game01`. Wereldproef: `docker compose down` en `up -d` (nooit `-v`: dat wist de wereld).

### 16.3 Metingen (06-12-2026)

| # | Meting | Resultaat |
|---|---|---|
| 1 | `docker compose ps` | `healthy`; poorten gebonden aan `10.20.27.183:25565` en `100.85.34.87:25565` |
| 2 | `sudo ss -tlnp \| grep 25565` | `docker-proxy` luistert enkel op die twee adressen |
| 3 | logregel | `Starting minecraft server version 26.3` |
| 4 | `server.properties` | `online-mode=true`, `white-list=true`, `enforce-whitelist=true`, `enable-rcon=false`, `max-players=5`, `view-distance=8`, `simulation-distance=6` |
| 5 | `docker inspect` (geheugen) | `2684354560` bytes (2,5 GiB) |
| 6 | `whitelist.json` | bevat één speler (naam hier niet vermeld) |
| 7 | `Test-NetConnection 10.20.27.183 -Port 25565` vanaf het werkstation | `True` |
| 8 | `Test-NetConnection` naar poort 25575 (lab en Tailscale) | `False` (RCON dicht) |
| 9 | Minecraft Java-client 26.3 naar `10.20.27.183` | verbinding gelukt |
| 10 | `docker compose down` en `up -d`, daarna opnieuw verbinden | wereld behouden |
| 11 | Tailscale-groep: zonder groep geweigerd, in de groep toegestaan, na verwijderen weer geweigerd | zie `VPN-02`, `VPN-03`, `MC-02` in `docs/testing/acceptance-tests.md` |

### 16.4 Nog te bewijzen (⏳)

- ⏳ Join met een Minecraft-client via Tailscale (`MC-01`) en een weigering van een niet-gewhiteliste speler.
- ⏳ Rebootproef van `game01`: bindt Docker het Tailscale-adres nog nadat `tailscaled` gestart is?
- ✅ Image vastgepind op digest (`itzg/minecraft-server@sha256:34d096de...`, "latest" op 06-12-2026) en CPU-limiet `cpus: "1.5"` van 2 vCPU gezet; `docker inspect` toont `NanoCpus=1500000000` en `Memory=2684354560`; container na herstart `healthy`.
- ⏳ `DOCKER-USER`-regels: poort 25565 op het labadres is nu bereikbaar voor het hele `/16`-labnetwerk (dus ook voor andere groepen). Dat is volgens de opdracht "lokaal rechtstreeks bereikbaar", maar het risico hoort in `docs/testing/risk-register.md`.
- ⏳ Resourcemeting onder belasting (`PVE-01`).

## 17. Interne DNS en Split DNS (mijlpaal 6)

### 17.1 Ontwerp

- `pixelpeak.test` is een gereserveerd testdomein (RFC 2606/6761) en bestaat niet in het publieke DNS.
- Op `edge01` draaien twee CoreDNS-containers met de `hosts`-plugin: `pp-dns-lan` (`10.20.27.181:53`, labview) en `pp-dns-ts` (`100.99.30.35:53`, Tailscale-view).
- Namen: `jellyfin`, `auth`, `admin`, `join`, `map` wijzen naar `edge01` (Traefik); `minecraft` wijst rechtstreeks naar `game01` (lab `10.20.27.183`, Tailscale `100.85.34.87`).
- Tailscale: Console → DNS → Nameserver `100.99.30.35`, beperkt tot het domein `pixelpeak.test`; Override DNS servers uit; MagicDNS aan.
- Policy: grant `autogroup:member` naar `tag:edge` op TCP/UDP 53, zonder applicatierechten.

### 17.2 Hardening van de containers

`read_only`, `cap_drop: ALL` met enkel `NET_BIND_SERVICE`, `no-new-privileges`, `mem_limit: 64m`; poorten enkel gebonden aan de twee adressen van `edge01`.

### 17.3 Metingen

| # | Controle | Resultaat |
| --- | --- | --- |
| 1 | `docker ps` op `edge01` | `pp-dns-lan` en `pp-dns-ts` draaien |
| 2 | labview: `nslookup jellyfin.pixelpeak.test 10.20.27.181` | `10.20.27.181` |
| 3 | labview: `nslookup google.com 10.20.27.181` | `Query refused` |
| 4 | Tailscale-view op testtoestel (Gmail): `Resolve-DnsName minecraft.pixelpeak.test` | `100.85.34.87` |
| 5 | idem op werkstation (beheerder) | `100.85.34.87` |
| 6 | `Resolve-DnsName jellyfin.pixelpeak.test` | `100.99.30.35` |
| 7 | `Resolve-DnsName www.vives.be` | lost op (Split DNS kaapt geen internet-DNS) |
| 8 | `Resolve-DnsName bestaatniet.pixelpeak.test` | `RCODE_SERVER_FAILURE` |

Resultaat: zie `DNS-01` in `docs/testing/acceptance-tests.md`.

### 17.4 Nog te bewijzen (⏳)

- ⏳ Rebootproef van `edge01`: starten de DNS-containers en binden ze het Tailscale-adres nog na een herstart?
- ✅ Images vastgepind op digest (CoreDNS 1.15.0, `sha256:0a9d8c8d...`); beide containers herstart, Tailscale-view en labview opnieuw gecontroleerd.
- ⏳ Open beslissing F25: DNS voor `.test` binnen containers.

## 18. Jellyfin op `media01` (mijlpaal 8)

### 18.1 Ontwerp

- Image vastgepind op digest (`jellyfin/jellyfin@sha256:fea863d0...`, versie 12.4.0).
- Container draait als gebruiker `1001:1001` (geen root), `cap_drop: ALL`, `no-new-privileges`; configuratie en cache in bind-mounts in `~/jellyfin`; mediamap alleen-lezen.
- Limieten: `cpus: "1.0"`, `mem_limit: 1536m` (van 2 vCPU en ±5,4 GB; ruimte voor Authentik en PostgreSQL volgt).
- Poort 8096 enkel gepubliceerd op het labadres van `media01` (`10.20.27.182`), niet op het Tailscale-adres.

### 18.2 Poortbeperking (PRX-02)

Docker-poorten lopen via DNAT en de `forward`-hook, dus de `input`-regels zien ze niet. In `inet pixelpeak` staat daarom een `forward`-chain (prioriteit `filter - 1`, policy `accept`) die op de oorspronkelijke bestemming matcht (`ct original ip daddr` en `ct original proto-dst`) en alles behalve `10.20.27.181` weigert. De regel is beperkt tot de heenrichting (`ct direction original`): zonder dat trof hij ook de antwoorden van de container.

Activeren gebeurde met de rollbacktimer (`systemd-run --on-active=300 ...`), daarna `stop nft-rollback.timer` en `enable nftables`.

Tailscale-pad: op het testtoestel (gewone tailnetgebruiker, Gmail) geeft `Test-NetConnection 100.96.132.20 -Port 8096` `TcpTestSucceeded: False` en `PingSucceeded: False`. Het pakket vertrekt via het Wi-Fi-interface en niet via Tailscale: `media01` is voor die identiteit niet zichtbaar (geen grant naar `tag:media`), dus er is geen route. De poort is bovendien niet op het Tailscale-adres gepubliceerd.

### 18.3 Metingen

| # | Controle | Resultaat |
| --- | --- | --- |
| 1 | `docker inspect pp-jellyfin` | `NanoCpus=1000000000`, `Memory=1610612736` |
| 2 | eerste start met `user: 1000:1000` | crashlus: `Access to the path '/config/log' is denied`; oorzaak: gebruiker op `media01` heeft ID 1001 |
| 3 | na `user: 1001:1001` | container `healthy`, `/health` geeft `200 Healthy` |
| 4 | vóór de regel: werkstation en `edge01` naar `:8096/health` | beide `Healthy` |
| 5 | eerste versie van de regel | werkstation en `edge01` beide geweigerd (antwoorden gedropt) |
| 6 | met `ct direction original` | werkstation time-out, `edge01` `Healthy`, SSH werkt |

Resultaat: zie `PRX-02` in `docs/testing/acceptance-tests.md`.

### 18.4 Nog te bewijzen (⏳)

- ✅ Jellyfin-beheerder aangemaakt via SSH-tunnel (wachtwoord niet in Git); bibliotheek leeg.
- ✅ Tailscale-pad van `PRX-02`: `media01` onzichtbaar en poort geweigerd voor een gewone tailnetgebruiker.
- ⏳ Rebootproef van `media01`: start Jellyfin op en blijft de forward-regel actief?
- ✅ OIDC via Authentik (§18.5); `JEL-01` en `JEL-02` geslaagd op 07-12-2026.
- ⏳ Jellyfin via Tailscale en Traefik (`VPN-01`, `VPN-04`); alle routes samen (`PRX-01`).
- ⏳ Lokale wachtwoordlogin voor niet-beheerders beperken (zie risicoregister R21).

### 18.5 OIDC met Authentik (JEL-01, JEL-02)

**Keuze.** Jellyfin heeft geen ingebouwde OIDC. Het originele project (`9p4/jellyfin-plugin-sso`) is op 12-05-2026 gearchiveerd; de enige bruikbare kandidaat voor Jellyfin 12.4 is de fork van K0lin (versie 5.1.1, `targetAbi 12.0.0.0`). De README noemt het project alpha, alleen voor de webinterface en Quick Connect, en zonder logout-callback. Dit risico staat in het risicoregister (R19). Installatie: repository van de fork toegevoegd in Dashboard → Plugins → Repositories, plugin gevonden met het filter *Available* en geïnstalleerd, daarna `docker restart pp-jellyfin`.

**Authentik.**

- OAuth2/OIDC-provider voor Jellyfin, client type *Confidential*, grant types alleen *Authorization Code* en *Refresh token*, redirect-URI (strict): `http://jellyfin.pixelpeak.test/sso/OID/redirect/pixelpeak`, scopes `openid`, `profile`, `email`, signing key: het zelfondertekende certificaat van Authentik.
- Applicatie `Jellyfin` met Launch URL `http://jellyfin.pixelpeak.test/sso/OID/start/pixelpeak`. De toegang wordt geregeld in het tabblad **Policy / Group / User Bindings** met één binding op de groep `pp-media-users`. Het veld *Group* van de applicatie is alleen een label op het dashboard en regelt geen toegang.

**Jellyfin (plugin-instellingen; Client ID en secret staan niet in Git).**

| Instelling | Waarde |
| --- | --- |
| Provider | `pixelpeak` |
| Endpoint | `http://auth.pixelpeak.test/application/o/jellyfin/` |
| Roles | `pp-media-users` |
| Role claim | `groups` |
| Admin roles | leeg |
| Enable authorization by plugin | aan |
| Enable all folders | aan, met bibliotheek `PixelPeak Media` aangevinkt (⏳ uitzetten bij meerdere bibliotheken) |
| Disable OpenID HTTPS discovery | aan (labomgeving op HTTP; risicoregister R20) |
| Preserve admin permissions | aan |

De loginknop staat in Dashboard → Branding → *Login disclaimer*: `<form action="/sso/OID/start/pixelpeak"><button class="raised block emby-button button-submit">Sign in with SSO</button></form>`.

**Server-side bereikbaarheid.** De container moet Authentik zelf bereiken om de code in te wisselen. Daarvoor staat in `media01/jellyfin/compose.yml` `extra_hosts: "auth.pixelpeak.test:10.20.27.181"`, zodat het verkeer via Traefik op `edge01` loopt (`getent hosts` in de container geeft `10.20.27.181`).

**Gevonden fouten.**

| Symptoom | Oorzaak | Oplossing |
| --- | --- | --- |
| `getent hosts auth.pixelpeak.test` leeg in de container | `.test`-namen resolven niet in de container | `extra_hosts` (F25) |
| `Error redeeming code: invalid_client` | providerinstellingen in de plugin niet opgeslagen | opnieuw invullen en **Save** |
| `Error contacting userinfo endpoint: Forbidden` | scope `openid profile email` ontbrak in de plugin | scope ingevuld |
| login toont niets van de eigen applicaties | alle grant types stonden aan; het veld *Group* werd gebruikt als toegangsregel | grant types beperkt; toegang via bindings |

**Resultaat.** `JEL-01`: `PASS`; `JEL-02`: `PASS` (zie `docs/testing/acceptance-tests.md`). De lokale beheerder `hengda` blijft bestaan als noodtoegang (R21).



## 19. Traefik op `edge01` (mijlpaal 8)

### 19.1 Ontwerp

- Image vastgepind op digest (`traefik@sha256:00c97349...`, versie 3.8.0).
- File provider (`edge01/traefik/dynamic/routes.yml`): geen Docker-socket in de container, geen dashboard (`api.dashboard=false`, `api.insecure=false`).
- Entrypoint `web` (poort 80) gepubliceerd op het labadres (`10.20.27.181`) en het Tailscale-adres (`100.99.30.35`) van `edge01`, niet op `0.0.0.0`.
- `aliasHeadersStrategy=delete`: headers die een andere headernaam nabootsen (bv. `X_Auth_User`) worden verwijderd, als voorbereiding op de header-spoofingtests (`IAM-02`).
- Container: `read_only`, `cap_drop: ALL` met enkel `NET_BIND_SERVICE`, `no-new-privileges`, `cpus: "0.5"`, `mem_limit: 128m`.
- Routes: `jellyfin`, `auth`, `admin`, `join` en `map` (`edge01/traefik/dynamic/routes.yml`). Op `join`, `admin` en `map` zit de middleware `secure-headers` (08-12-2026, zie `docs/access/reverse-proxy.md` §5.1). `jellyfin` en `auth` hebben bewust geen forward auth: Jellyfin meldt aan via OIDC (§18.5), Authentik is zelf de loginpagina. `admin` en `map` gebruiken de middleware `authentik-fwd`.
- Tailscale-policy: grant `autogroup:member` naar `tag:edge` voor TCP/UDP 53 en TCP 80.
- Poort 80 hoeft niet in `INPUT`: een gepubliceerde Docker-poort loopt via DNAT en `FORWARD`.

### 19.2 Metingen (06-12-2026)

| # | Controle | Resultaat |
| --- | --- | --- |
| 1 | `docker compose ps` op `edge01` | `pp-traefik` draait; poorten `10.20.27.181:80` en `100.99.30.35:80` |
| 2 | opstartlog | waarschuwing over `aliasHeadersStrategy`; verdwenen na `--entrypoints.web.http.aliasHeadersStrategy=delete` |
| 3 | werkstation (lab): `curl.exe -H "Host: jellyfin.pixelpeak.test" http://10.20.27.181/health` | `Healthy` |
| 4 | werkstation: `curl.exe http://10.20.27.181:8080/` (dashboardpoort) | `000`: er luistert niets |
| 5 | werkstation (Tailscale): `Test-NetConnection 100.99.30.35 -Port 80` | `True`, interface `Tailscale` |
| 6 | `Invoke-WebRequest http://jellyfin.pixelpeak.test/health` | eerst "Unable to connect" (grant voor TCP 80 ontbrak), na het toevoegen `200 Healthy` |

### 19.3 Stand en open punten

- ✅ Alle routes bestaan en landen op de bedoelde backend (`PRX-01`), backendpoorten en dashboard zijn niet breed bereikbaar (`PRX-03`), het Tailscale-pad is bewezen (`VPN-01`).
- ✅ Rebootproef van `edge01`: na een herstart draaien DNS en Traefik weer en zijn de routes bereikbaar (`PVE-01`, 08-12-2026).
- ✅ Besluit over TLS: voorlopig HTTP in het lab (`docs/architecture/decisions/0007-http-zonder-tls-in-het-lab.md`).
- ⏳ WebSockets en de instelling van Traefik als gekende proxy in Jellyfin zijn niet apart getest; `maxResponseBodySize` voor forward auth ook niet (`docs/access/reverse-proxy.md`).

## 20. Authentik op media01 (mijlpaal 9, deel 1)

**Doel:** centrale identiteitsprovider. Authentik draait op media01 en is alleen via Traefik op edge01 bereikbaar.

**Stack** (`~/authentik`, bron: `media01/authentik/compose.yml`): `postgresql` (postgres:16-alpine, geen gepubliceerde poort), `server` (`ghcr.io/goauthentik/server:2026.11.0`, poort 9000 op het LAN-IP van media01) en `worker` (zelfde image). Alle services hebben `no-new-privileges`, CPU- en geheugenlimieten, en geen Docker-socket. Geheimen staan in `~/authentik/.env` (chmod 600, alleen op media01, niet in Git). `.env.example` bevat enkel placeholders.

**Isolatie van poort 9000:** de `forward`-keten in `media01/firewall/nftables.conf` laat verkeer naar 10.20.27.182:9000 enkel toe van 10.20.27.181 (edge01). Zonder `ct direction original` zouden ook antwoordpakketten gedropt worden.

**Eerste setup:** de flow `/if/flow/initial-setup/` laat de eerste bezoeker `akadmin` instellen. De firewall stond daarom al actief vóór de eerste start. De setup is uitgevoerd via een SSH-tunnel (`ssh -L 9000:10.20.27.182:9000 hengda@10.20.27.182`). Localhost op de pc is alleen het eindpunt van die tunnel.

**Bevinding:** na het opslaan toont de setup-flow "Something went wrong". De logs tonen `AttributeError: 'NoneType' object has no attribute 'email'` in de avatar-stap, omdat de sessie op dat moment nog anoniem is. De gebruiker is wel aangemaakt en inloggen werkt. Het is cosmetisch.

**Bewijs (2026-12-07):**
- `docker compose ps`: server, worker en postgres draaien (de eerste start duurde enkele minuten door databasemigraties).
- Vanaf de pc zonder tunnel is poort 9000 op media01 niet bereikbaar (`TcpTestSucceeded: False`).
- `curl.exe http://auth.pixelpeak.test/-/health/live/` via Traefik geeft `200`.
- Inloggen als `akadmin` werkt, het dashboard toont Status OK en 1 van 1 outpost healthy.

**Bewezen daarna (07-12-2026):** groepen en testidentiteiten, enrollment met uitnodiging (`IAM-03`, `IAM-04`), TOTP voor IT-beheer (`IAM-01`), forward auth (`IAM-02`, `MAP-01` t/m `MAP-03`) en OIDC voor Jellyfin (§18.5). Daarna ook bewezen: goedkeuring en offboarding (`IAM-06`, 07-12-2026), uitval van Authentik (`FAIL-01`, 08-12-2026) en de herstartproef van `media01` (`PVE-01`, 08-12-2026). ⏳ Back-up van de Authentik-database niet ingericht.

## 21. Uitnodigingspagina en adminapp op media01 (mijlpaal 9, deel 2)

**Uitnodigingspagina** (`~/join-page`, bron `media01/join-page/`): `nginxinc/nginx-unprivileged` (pin op digest), statische `index.html`, alleen-lezen bestandssysteem, poort `10.20.27.182:8081`. Route `join.pixelpeak.test` in Traefik, zonder login.

**Adminapp** (`~/adminapp`, bron `media01/adminapp/`): kleine Python-app die de ontvangen identiteitsheaders toont, `python:3.13-alpine` (pin op digest), poort `10.20.27.182:8080`. De route `admin.pixelpeak.test` met forward auth, groep `pp-it-admins` en TOTP is bewezen met `IAM-01` en `IAM-02` (07-12-2026).

**Firewall:** de `forward`-keten in `media01/firewall/nftables.conf` beperkt 8080 en 8081 tot `10.20.27.181` (`edge01`), net als 8096 en 9000. Activering met rollback-timer (5 minuten) op `media01`, daarna de timer gestopt; `nftables` staat op `enabled`.

**Bewijs:** `WEB-01` en `WEB-02` (`docs/testing/acceptance-tests.md`).




