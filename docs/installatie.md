# Installeren vanaf nul

Van een lege Debian naar een werkende monitor die je Proxmox toont. Je hoeft niets van de code te kennen.

```mermaid
flowchart LR
    A["1. Machine"] --> B["2. Docker"] --> C["3. Monitor ophalen"] --> D["4. Starten"]
    D --> E["5. Openen"] --> F["6. Token in Proxmox"] --> G["7. Verbinding toevoegen"]
```

> **Let op:** na stap 4 is er nog **geen login**. Wie de pagina kan openen, is beheerder. Daarom luistert de
> monitor alleen op de machine zelf en open je hem via een SSH-tunnel. Voor gebruik door meerdere mensen:
> [In gebruik nemen met login](#in-gebruik-nemen-met-login).

## Wat je nodig hebt

- Een Proxmox-server, of een andere machine, voor een kleine LXC of VM met **Debian 13**: 2 cores, 4 GB
  geheugen en 20 GB schijf is ruim genoeg.
- Internet op die machine.
- Op je eigen pc een terminal met `ssh`.

## 1. De machine klaarzetten

Maak in Proxmox een VM met Debian 13, of een LXC-container met het Debian 13-sjabloon.

Gebruik je een **LXC**, zet dan vóór het starten onder **Options → Features** de vinkjes **nesting** en
**keyctl** aan. Zonder die twee werkt Docker er niet in.

Log in op de machine als `root`. Alle commando's hieronder voer je daar uit, tenzij er iets anders staat.

Het wachtwoord bij het aanmaken is dat van `root` in de nieuwe machine. Kies een nieuw wachtwoord, niet dat
van je Proxmox.

Geef de machine een **vast IP-adres** (bij een LXC onder **Network**: *Static*, bijvoorbeeld
`192.168.0.20/24`, met het adres van je router als gateway). Kies een adres buiten het DHCP-bereik van je
router, anders kan ook een gsm of ander toestel het krijgen. Het containernummer bepaalt het adres niet.

Zet bij **Options → Start at boot** het vinkje aan, anders blijft de monitor uit na een herstart van Proxmox.

Je logt straks met SSH in vanaf je pc. In een LXC kan `root` dat standaard niet met een wachtwoord. Maak daarom
in de machine een gewone gebruiker: `adduser beheer`.

## 2. Docker installeren

```sh
apt update
apt install -y ca-certificates curl git openssh-server
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $VERSION_CODENAME stable" > /etc/apt/sources.list.d/docker.list
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Controleer:

```sh
docker run --rm hello-world
```

Zie je *Hello from Docker!*, dan is het goed.

## 3. De monitor ophalen en instellen

```sh
git clone https://github.com/kyell182/proxmox-monitor.git /opt/proxmox-monitor
cd /opt/proxmox-monitor
cp .env.example .env
cp server/.env.example server/.env
sed -i 's/^OIDC_ISSUER=.*/OIDC_ISSUER=/' .env server/.env
sed -i 's/^SOURCE=.*/SOURCE=none/' server/.env
```

De laatste twee regels zetten de login uit en zorgen dat de monitor leeg begint. Wil je eerst rondkijken met
verzonnen gegevens, zet dan `SOURCE=demo` in `server/.env`.

## 4. Starten

```sh
docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build
```

De eerste keer duurt dit een paar minuten. Controleer daarna:

```sh
docker compose -f docker-compose.yml -f docker-compose.local.yml ps
```

Bij `monitor` hoort na ongeveer een halve minuut `healthy` te staan.

## 5. Openen vanaf je pc

Zoek het adres van de machine met `ip -4 addr`. Open op **je eigen pc** een terminal en laat deze openstaan:

```sh
ssh -L 8080:localhost:80 beheer@<adres-van-de-machine>
```

Bij de eerste keer vraagt SSH of je de vingerafdruk vertrouwt. Vergelijk die met de uitvoer van dit commando in
de machine zelf:

```sh
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

Ga in je browser naar **<http://monitor.localhost:8080>**. Je ziet een lege monitor met rechtsboven de knop
**Instellingen**.

## 6. In Proxmox een token maken dat alleen kan lezen

In de webinterface van de Proxmox die je wil volgen:

1. **Datacenter → Permissions → Users → Add**: gebruiker `monitor`, realm *Proxmox VE authentication server*.
   Typ alleen `monitor`, zonder `@pve`, en kies niet de realm *Linux PAM*. Kies een willekeurig lang
   wachtwoord; je gebruikt het verder niet.
2. **Datacenter → Permissions → Add → User Permission**: path `/`, user `monitor@pve`, role **PVEAuditor**.
3. **Datacenter → Permissions → API Tokens → Add**: user `monitor@pve`, token id `web`, en **vink
   *Privilege Separation* uit**.
4. Kopieer het **secret** meteen. Proxmox toont het maar één keer.
5. Haal het certificaat op. Voer dit uit in de shell van de Proxmox-server zelf (klik links op de node, niet op
   de monitor-machine) en kopieer de hele uitvoer, met de regels `BEGIN` en `END`:

   ```sh
   cat /etc/pve/pve-root-ca.pem
   ```

## 7. De verbinding toevoegen

In de monitor: **Instellingen → Proxmox-verbindingen → Verbinding toevoegen**.

| Veld | Invullen |
|---|---|
| Naam | bijvoorbeeld `Thuis` |
| Token-id | `monitor@pve!web` |
| Token-geheim | het secret uit stap 6 |
| Adres | `https://<adres-van-proxmox>:8006`: het adres van **Proxmox**, niet van de monitor (bij een cluster elke node op een eigen regel) |
| Certificaat van Proxmox | de uitvoer uit stap 6 |

Klik op **Verbinding testen** en daarna op **Opslaan**. Na enkele seconden staat de locatie op de startpagina.
Schijven en back-ups verschijnen iets later.

Klaar. De rest is optioneel.

## Daarna

| Wat | Waar |
|---|---|
| Back-up van de machine | **Datacenter → Backup**: neem de machine op in een back-upjob. Zie ook [Onderhoud](#onderhoud). |
| VM's die altijd moeten draaien | Geef ze in Proxmox de tag `always-on`. Andere tags: zie de [README](../README.md#tags-in-proxmox). |
| E-mailmeldingen | **Instellingen → E-mail** (mailserver, bij Gmail `smtp.gmail.com` met een app-wachtwoord; dan *testmail*) en **Meldregels** (ontvanger invullen, of een nieuwe regel uit een sjabloon). |
| Een tv of tweede scherm | **Instellingen → Schermen**. |
| Een locatie in een ander netwerk | [agent.md](agent.md). De monitor moet dan via https bereikbaar zijn, zie hieronder. |
| Wie met wie praat, op de kaart | De teller in [agent.md](agent.md#verkeer-tussen-vms-en-containers-optioneel). |
| Vragen stellen aan een AI | In de webpagina: [assistent.md](assistent.md). Via Claude: [mcp.md](mcp.md). |
| Machines laten aanmaken of beheren | [opdrachten.md](opdrachten.md), alleen met login. |

## In gebruik nemen met login

De opstelling hierboven is om te testen en voor jezelf. Voor anderen heb je nodig:

- een **Traefik** die https verzorgt, en een **Authentik** (of andere OpenID Connect-provider) voor de login;
- een hostnaam die naar de machine wijst.

Die twee installeren valt buiten deze handleiding, zie de documentatie van
[Traefik](https://doc.traefik.io/traefik/) en [Authentik](https://docs.goauthentik.io/). Draaien ze al, volg
dan [beheerder.md](beheerder.md) voor wat er in Authentik en Traefik moet staan. Draait Traefik op een andere
machine, volg dan [Traefik op een andere machine](beheerder.md#traefik-op-een-andere-machine). Op dezelfde
machine pas je dit aan:

In `.env`:

```ini
MONITOR_HOST=monitor.voorbeeld.nl
PUBLIC_URL=https://monitor.voorbeeld.nl
OIDC_ISSUER=https://authentik.voorbeeld.nl/application/o/proxmox-monitor/
TRAEFIK_NETWORK=proxy
TRAEFIK_ENTRYPOINT=websecure
TRAEFIK_CERTRESOLVER=letsencrypt
```

In `server/.env`: `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET` en een `SESSION_SECRET`. Dat laatste maak je met
`openssl rand -base64 48`.

Stop de testopstelling en start met het andere bestand:

```sh
docker compose -f docker-compose.yml -f docker-compose.local.yml down
docker compose -f docker-compose.yml -f docker-compose.traefik.yml up -d --build
```

Je instellingen blijven bewaard. Na een herstart zonder `local` gebruik je in alle commando's hieronder
`docker-compose.traefik.yml` in plaats van `docker-compose.local.yml`.

## Onderhoud

Voer deze commando's uit in `/opt/proxmox-monitor`.

**Bijwerken naar de nieuwste versie**

```sh
git pull
docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build
```

**Back-up** van je instellingen en de sleutel die de geheimen leest. Bewaar het bestand op een veilige plek:
wie het heeft, heeft ook je tokens.

```sh
docker run --rm -v proxmox-monitor_monitor-data:/data -v proxmox-monitor_monitor-keys:/keys -v "$PWD":/backup debian:trixie-slim tar czf /backup/monitor-backup.tar.gz /data /keys
```

**Terugzetten**, ook op een nieuwe machine na stap 1 tot 4:

```sh
docker compose -f docker-compose.yml -f docker-compose.local.yml stop monitor
docker run --rm -v proxmox-monitor_monitor-data:/data -v proxmox-monitor_monitor-keys:/keys -v "$PWD":/backup debian:trixie-slim tar xzf /backup/monitor-backup.tar.gz -C /
docker compose -f docker-compose.yml -f docker-compose.local.yml start monitor
```

## Werkt het niet?

| Wat je ziet | Kijk hier |
|---|---|
| `docker run` geeft in een LXC een foutmelding over rechten | Zet **nesting** en **keyctl** aan en herstart de container. |
| De browser toont niets op `monitor.localhost:8080` | Staat de SSH-tunnel van stap 5 nog open? Gebruik precies dit adres, niet `localhost`. |
| SSH meldt *REMOTE HOST IDENTIFICATION HAS CHANGED* | Vergelijk de vingerafdruk (stap 5). Klopt die met je machine, wis dan de oude met `ssh-keygen -R <adres>`. Klopt ze niet, dan gebruikt een ander toestel hetzelfde adres. |
| Op je gsm of een andere pc opent het adres van de machine niets | Zo bedoeld: zonder login is de monitor alleen via de SSH-tunnel te bereiken. Zie [In gebruik nemen met login](#in-gebruik-nemen-met-login). |
| *404 page not found* | De monitor start nog. Wacht een halve minuut. |
| *Verbinding testen* meldt een certificaatfout | Plak het hele CA-bestand, en gebruik als adres de naam of het IP van de Proxmox zelf. |
| De locatie is leeg of toont weinig | Staat de rol **PVEAuditor** op `/`, en is *Privilege Separation* uit? |
| Iets anders | `docker compose -f docker-compose.yml -f docker-compose.local.yml logs monitor` |
