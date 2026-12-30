# Checklist voor een schone installatie

Alles wat er moet gebeuren, in volgorde, met hoe je controleert of een stap gelukt is. De commando's en de uitleg
staan in [installatie.md](installatie.md) en [opdrachten.md](opdrachten.md); hier vink je af.

## Wat heb je nodig?

```mermaid
flowchart TD
    A["1. Basis<br/>meekijken"] --> B["2. Inloggen en https"]
    B --> C["3. Assistent<br/>vragen stellen"]
    B --> D["4. AI-opdrachten<br/>machines maken en beheren"]
    D --> E["5. Linux-VM's<br/>uit een cloud-image"]
    D --> F["6. Vanaf een ISO<br/>zelf installeren"]
    F --> G["7. Automatisch<br/>installeren"]
```

Elk blok bouwt op het blok erboven. Stop waar het genoeg is; alles na blok 1 is optioneel.

## 1. Basis: meekijken

- [ ] Een LXC of VM met Debian 13 (2 cores, 4 GB, 20 GB) met een **vast IP-adres** en *Start at boot*
- [ ] Bij een LXC: **nesting** en **keyctl** aan
- [ ] Docker geïnstalleerd — controle: `docker run --rm hello-world`
- [ ] Code opgehaald, `.env` en `server/.env` gemaakt uit de voorbeelden
- [ ] In `.env`: `COMPOSE_FILE` gezet
- [ ] In `server/.env`: `SOURCE=none`
- [ ] `docker compose up -d --build` — controle: `docker compose ps` toont `healthy`
- [ ] In Proxmox: gebruiker `monitor@pve`, rol **PVEAuditor** op `/`, token zonder *Privilege Separation*
- [ ] Verbinding toegevoegd onder **Instellingen → Verbindingen** — controle: de locatie staat op de startpagina

## 2. Inloggen en https

- [ ] Traefik en Authentik (of andere OpenID Connect), een hostnaam die naar de machine wijst
- [ ] In Authentik: groepen `monitor-admin` en `monitor-viewer`, en jezelf in de eerste
- [ ] In `.env`: `MONITOR_HOST`, `PUBLIC_URL`, `OIDC_ISSUER`, de `TRAEFIK_`-waarden
- [ ] In `server/.env`: `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET`, `SESSION_SECRET`
- [ ] Controle: de monitor vraagt om in te loggen

## 3. Assistent

- [ ] Een AI-server met een model dat **tool calling** kan
- [ ] Ingesteld onder **Instellingen → AI** — controle: knop **Testen**, daarna de knop **Assistent** bovenaan
- [ ] Optioneel: een tweede AI die elk voorstel controleert

## 4. AI-opdrachten

In de shell van de Proxmox-server, met [één commando](proxmox-rechten.md) of
[met de hand](proxmox-handmatig.md#ai-opdrachten):

- [ ] Pool `ai`, rol `AiMachines`, gebruiker `ai-actions@pve` met token
- [ ] Rechten op de pool, de opslag voor machines, de opslag `local`, de netwerkbrug en `/nodes` (lezen)
- [ ] Het geheim van het token gekopieerd (wordt **één keer** getoond)

Op de monitor:

- [ ] `pve-root-ca.pem` van die Proxmox in `server/certs/`
- [ ] In `server/.env`: `ACTIONS_TOKEN_ID`, `ACTIONS_TOKEN_SECRET`, `ACTIONS_POOL`, `ACTIONS_STORAGE`, `ACTIONS_BRIDGE`
- [ ] Optioneel: `ACTIONS_SCRIPTS=on`, `ACTIONS_BACKUP_STORAGE`, VLAN's en grenzen onder **Instellingen → AI**
- [ ] `docker compose up -d` — controle: **Assistent → Nieuw** toont het formulier
- [ ] Proef: laat één kleine container maken en verwijder ze weer

## 5. Linux-VM's uit een cloud-image

- [ ] Opslag `local`: **Import** en **Snippets** aangevinkt bij *Content*
- [ ] Cloud-image opgehaald in `/var/lib/vz/import/`
- [ ] Bestandje `monitor-agent.yaml` in `/var/lib/vz/snippets/`
- [ ] Extra rechten op de rol: `VM.Config.Cloudinit VM.Config.CDROM VM.Config.HWType VM.GuestAgent.Audit`
- [ ] In `server/.env`: `ACTIONS_VM_SNIPPET=local:snippets/monitor-agent.yaml` en `ACTIONS_SCRIPTS=on`
- [ ] Proef: een Linux-VM met het pakket `nginx` — controle: het adres van de VM toont de nginx-pagina

## 6. Vanaf een ISO

- [ ] Een ISO onder **local → ISO Images** in Proxmox
- [ ] Rechten op de rol: `VM.Config.CDROM VM.Config.HWType`
- [ ] Proef: **Vanaf ISO**, 1 VM — controle: **Console openen** toont het opstartmenu

## 7. Automatisch installeren

- [ ] De ISO **Ubuntu Server** (`ubuntu` en `live-server` in de naam) of **Debian netinst** (`debian` en `netinst`), **Fedora Server**, **Rocky** of **AlmaLinux** (minimal of dvd), of een ISO waarvoor je [een eigen installer](installers.md) maakte
- [ ] De nieuwe VM kan op het internet (Debian en Fedora netinst, en overal voor de guest agent)
- [ ] Extra rechten op de rol: `VM.Console VM.GuestAgent.Audit`
- [ ] In `.env`: `:docker-compose.install.yml` achteraan `COMPOSE_FILE`
- [ ] In `server/.env`: `INSTALL_URL=http://<adres-van-de-monitor>:8099`
- [ ] De VM's kunnen dat adres bereiken (zelfde netwerk of VLAN, geen firewall ertussen)
- [ ] `docker compose up -d` — controle: bij **Vanaf ISO** staat het vinkje **Automatisch installeren**
- [ ] Proef: 1 VM — controle: na ongeveer een kwartier (hangt af van je hardware) staat op de kaart *... is geïnstalleerd*, met een adres
- [ ] Met een script: `ACTIONS_SCRIPTS=on`, en de monitor bereikt de VM op poort 22
- [ ] Optioneel: **Machines tegelijk aanmaken** verhogen onder **Instellingen → AI** (1 of 2 bij harde schijven)
- [ ] Alleen als de AI vanaf een ISO mag installeren (experimenteel): `ACTIONS_SCREEN_MODEL` op een **model met vision**
- [ ] Alleen voor opleidingen en trainingen: `ACTIONS_EXERCISES=on` in `server/.env` voor oefeningen met bewuste fouten

## Een locatie met een agent die ook machines maakt

- [ ] De agent is bijgewerkt en meldt zich ([agent.md](agent.md))
- [ ] Een tweede token op de Proxmox van de locatie, met de rol `AiMachines` op de pool, de opslag en de brug
- [ ] In `agent.env`: `ACTIONS_TOKEN_*`, `ACTIONS_STORAGE`, `ACTIONS_BRIDGE` en alleen wat mag: `ACTIONS_MANAGE`,
      `ACTIONS_CREATE`, `ACTIONS_SCRIPTS`, `ACTIONS_EXERCISES`
- [ ] Voor automatisch installeren: `INSTALL_URL` en `docker-compose.agent.install.yml`
- [ ] Proef: **Assistent → + Container**, kies de locatie, 1 container — controle: ze staat in de Proxmox dáár

## Daarna

- [ ] Back-up van de volumes en de `.env`-bestanden ([installatie.md](installatie.md#19-bijwerken-en-back-up))
- [ ] Een meldregel met een ontvanger, en een testmail
- [ ] Werkt iets niet: [problemen.md](problemen.md)
