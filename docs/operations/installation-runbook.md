# Installation Runbook – VM's, baseline en Docker (Proxmox)

**Project:** PixelPeak Studios, Enterprise Networking (hoofdstuk 11), groep 9
**Uitvoerder:** Hengda Lin (individuele uitvoering met toestemming van de docent)
**Laatst bijgewerkt:** 06-12-2026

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
| Hostfirewall nftables (`INPUT`) actief op alle VM's | ✅ klaar (06-12-2026); herstarttest enkel `edge01` ⏳ | §13 |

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

**Nog niet gedaan (⏳):** herstarttest op `media01` en `game01`; IPv6-SSH testen; regels voor Traefik (80), DNS (53), Tailscale en de backendpoorten; `DOCKER-USER`-regels.

## 14. Volgende stappen

1. Proxmox: ballooning in de GUI bevestigen en de repositories regelen (enterprise-repository uit, no-subscription aan) ⏳.
2. Snapshots `baseline-docker` (genomen op 06-12-2026) na afloop van de tests opruimen; maximaal één snapshot per VM ⏳.
3. Tags `week-02` en `week-03` in Git zetten wanneer ze kloppen met de oplevermomenten ⏳.
4. Firewall uitbreiden bij elke nieuwe dienst (Traefik 80, DNS 53, backendpoorten via `DOCKER-USER`), daarna de negatieve tests `SEC-01`, `SEC-02`, `PRX-02` en `PRX-03` ⏳.

