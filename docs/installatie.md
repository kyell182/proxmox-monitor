# Installeren

Van een lege Debian tot een werkende monitor. Kennis van de code is niet nodig.

| Deel | Stappen | Nodig? |
|---|---|---|
| [De monitor draaien](#1-machine) | 1 tot 5 | ja |
| [Proxmox koppelen](#6-token-in-proxmox) | 6 en 7 | ja |
| [Voor anderen openstellen](#8-inloggen-en-https) | 8 | bij meer dan één gebruiker |
| [Bijwerken en back-up](#bijwerken-en-back-up) | | later |

```mermaid
flowchart LR
    B["Jouw browser"] --> M["Machine met Docker<br/>de monitor"]
    M -- "leest met een token" --> P["Proxmox"]
```

Verder lezen: [functies aanzetten](functies.md) · [alle instellingen](instellingen.md) · [checklist](checklist.md) ·
[problemen](problemen.md).

## Wat je nodig hebt

| Nodig | Uitleg |
|---|---|
| Een machine | een LXC of VM met **Debian 13**: 2 cores, 4 GB geheugen, 20 GB schijf |
| Internet | op die machine |
| Je eigen pc | met een terminal en `ssh` |

## 1. Machine

Maak de VM of LXC in Proxmox.

| Instelling | Wat je doet |
|---|---|
| Nesting en keyctl (alleen LXC) | aanzetten onder **Options → Features**, vóór het starten. Docker werkt anders niet |
| Vast IP-adres | buiten het DHCP-bereik van je router, bv. `192.168.0.20/24` |
| Start at boot | aanzetten onder **Options** |
| Gebruiker voor SSH | in een LXC kan `root` niet met een wachtwoord inloggen: `adduser beheer` |

Voer de commando's hieronder uit in die machine, als `root`.

## 2. Docker

```sh
apt update
apt install -y ca-certificates curl git openssh-server
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
  https://download.docker.com/linux/debian $VERSION_CODENAME stable" > \
  /etc/apt/sources.list.d/docker.list
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
docker run --rm hello-world
```

*Hello from Docker!* betekent dat het gelukt is.

## 3. Ophalen

```sh
git clone https://github.com/kyell182/proxmox-monitor.git /opt/proxmox-monitor
cd /opt/proxmox-monitor
cp .env.example .env
cp server/.env.example server/.env
sed -i 's/^OIDC_ISSUER=.*/OIDC_ISSUER=/' .env server/.env
sed -i 's/^SOURCE=.*/SOURCE=none/' server/.env
echo "COMPOSE_FILE=docker-compose.yml:docker-compose.local.yml" >> .env
```

De login staat nu uit en de monitor begint leeg. Wil je eerst rondkijken met verzonnen gegevens, zet dan
`SOURCE=demo` in `server/.env`.

## 4. Starten

```sh
docker compose up -d --build
docker compose ps
```

Na een paar minuten staat er `healthy` bij `monitor`.

## 5. Openen

> **Er is nog geen login.** Wie de pagina kan openen, is beheerder. Daarom luistert de monitor alleen op de machine
> zelf en kom je er via een SSH-tunnel.

Voer dit uit op **je eigen pc** en laat het openstaan. Het adres van de machine toont `ip -4 addr`.

```sh
ssh -L 8080:localhost:80 beheer@<adres-van-de-machine>
```

Open daarna **<http://monitor.localhost:8080>**.

## 6. Token in Proxmox

De monitor leest Proxmox met een token dat niets kan veranderen. Kies één van de twee manieren:

| Manier | Hoe |
|---|---|
| Met het script | [rechten in Proxmox](proxmox-rechten.md), keuze `lezen` |
| Met de hand | de stappen hieronder |

1. **Datacenter → Permissions → Users → Add**: gebruiker `monitor` (zonder `@pve`), realm *Proxmox VE
   authentication server*. Kies een lang wachtwoord; je gebruikt het niet meer.
2. **Datacenter → Permissions → Add → User Permission**: path `/`, user `monitor@pve`, role **PVEAuditor**.
3. **Datacenter → Permissions → API Tokens → Add**: user `monitor@pve`, token id `web`, **Privilege Separation uit**.
4. Kopieer het **secret**. Proxmox toont het maar één keer.
5. Haal het certificaat op in de shell van Proxmox, en kopieer alles van `BEGIN` tot en met `END`:

   ```sh
   cat /etc/pve/pve-root-ca.pem
   ```

## 7. Verbinding

Open **Instellingen** (onder het tandwiel rechtsboven) → **Verbindingen → Verbinding toevoegen**.

| Veld | Invullen |
|---|---|
| Naam | bv. `Thuis` |
| Token-id | `monitor@pve!web` |
| Token-geheim | het secret uit stap 6 |
| Adres | `https://<adres-van-proxmox>:8006`, bij een cluster elke node op een eigen regel |
| Certificaat van Proxmox | de uitvoer uit stap 6 |

Klik **Verbinding testen** en dan **Opslaan**. De locatie staat na enkele seconden op de startpagina.

## 8. Inloggen en https

Nodig voor meer gebruikers, voor agents en voor AI-opdrachten.

| Nodig | |
|---|---|
| Traefik | voor https ([documentatie](https://doc.traefik.io/traefik/)) |
| Authentik of een andere OpenID Connect-provider | voor de login ([documentatie](https://docs.goauthentik.io/)) |
| Een hostnaam | die naar de machine wijst |

| Groep in Authentik | Mag |
|---|---|
| `monitor-admin` | alles |
| `monitor-viewer` | alleen kijken |

Wat er in Authentik en Traefik moet staan, ook als Traefik op een andere machine draait: [beheerder.md](beheerder.md).

1. `.env` (vervang de regel `COMPOSE_FILE`):

   ```ini
   MONITOR_HOST=monitor.voorbeeld.nl
   PUBLIC_URL=https://monitor.voorbeeld.nl
   OIDC_ISSUER=https://authentik.voorbeeld.nl/application/o/proxmox-monitor/
   TRAEFIK_NETWORK=proxy
   TRAEFIK_ENTRYPOINT=websecure
   TRAEFIK_CERTRESOLVER=letsencrypt
   COMPOSE_FILE=docker-compose.yml:docker-compose.traefik.yml
   ```

2. `server/.env`: vul `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET` en `SESSION_SECRET` in (`openssl rand -base64 48`).
3. Wissel van opstelling. Je instellingen blijven bewaard.

   ```sh
   docker compose -f docker-compose.yml -f docker-compose.local.yml down
   docker compose up -d --build
   ```

## Bijwerken en back-up

In `/opt/proxmox-monitor`.

### Bijwerken

```sh
git pull
docker compose up -d --build
```

| Ook bijwerken | Hoe |
|---|---|
| Agents | `git pull` en `docker compose -f docker-compose.agent.yml up -d --build` op elke agentmachine. Gooi het volume `agent_data` niet weg |
| Geïnstalleerde app op gsm of pc | volledig sluiten en weer openen. Alleen bij een nieuw icoon op iPhone of iPad: opnieuw op het beginscherm zetten |

### Back-up maken

Met de instellingen, de sleutel voor de geheimen, de `.env`-bestanden en je [eigen installers](installers.md). Wie
dit bestand heeft, heeft ook je tokens.

```sh
docker run --rm -v proxmox-monitor_monitor-data:/data -v proxmox-monitor_monitor-keys:/keys -v \
  "$PWD":/backup debian:trixie-slim tar czf /backup/monitor-backup.tar.gz /data /keys /backup/.env \
  /backup/server/.env /backup/server/certs /backup/installers
```

### Terugzetten

Ook op een nieuwe machine, na stap 1 tot 4.

```sh
docker compose stop monitor
docker run --rm -v proxmox-monitor_monitor-data:/data -v proxmox-monitor_monitor-keys:/keys -v \
  "$PWD":/backup debian:trixie-slim tar xzf /backup/monitor-backup.tar.gz -C /
docker compose up -d
```
