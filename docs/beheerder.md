# Proxmox Monitor op een bestaande Traefik en Authentik

Voor de beheerder van de Docker-host waar Traefik en Authentik draaien.

Proxmox Monitor is een webpagina die laat zien hoe het met Proxmox-servers gaat: servers, opslag, VM's en
containers, met live cijfers en meldingen. Het draait als één container en logt in via Authentik (OpenID Connect).
De container heeft geen eigen Traefik; Traefik bereikt hem op poort 8000. Hij publiceert geen poorten, behalve
8099 als [automatisch installeren](machines.md#automatisch-installeren) aanstaat.

```mermaid
flowchart LR
    B["Browser"] -- "https" --> T["Traefik"]
    T -- "poort 8000" --> M["Proxmox Monitor"]
    B -- "inloggen" --> A["Authentik"]
    M -- "wie is dit?" --> A
    M -- "leest" --> P["Proxmox"]
```

## 1. Wat je instelt in Authentik

Maak een **OAuth2/OpenID-provider** en een **applicatie**:

| Instelling | Waarde |
|---|---|
| Applicatie, slug | `proxmox-monitor` |
| Provider type | OAuth2/OpenID Provider |
| Authorization flow | `default-provider-authorization-implicit-consent` |
| Client type | Confidential |
| Redirect URI (strict) | `https://<adres-van-de-monitor>/auth/callback` |
| Signing key | een certificaat (RS256), bijvoorbeeld het zelfondertekende van Authentik |
| Scopes | `openid`, `email`, `profile` |

Maak twee groepen en koppel ze aan de applicatie (tabblad *Policy / Group / User Bindings*):

| Groep | Rechten in de monitor |
|---|---|
| `monitor-admin` | alles |
| `monitor-viewer` | alleen kijken |

Wie in geen van beide groepen zit, wordt na het inloggen geweigerd. Zonder bindings kan elke gebruiker van
Authentik de applicatie openen, dus koppel de groepen echt aan de applicatie.

De groepen komen mee via de standaardscope `profile`; er is geen extra mapping nodig.

## 2. Wat je instelt in Traefik

De container sluit aan op een bestaand Docker-netwerk van Traefik en krijgt daar zijn labels. Je hoeft geen
bestand van Traefik aan te passen. Daarvoor zijn deze gegevens nodig:

| Gegeven | Voorbeeld |
|---|---|
| Naam van het Docker-netwerk dat Traefik bekijkt | `proxy` |
| Naam van het https-entrypoint | `websecure` |
| Naam van de certificaat-resolver | `letsencrypt` |
| Hostnaam voor de monitor, met DNS naar de host | `monitor.voorbeeld.nl` |

Het is een gewone router met `Host(...)`, https en een certificaat van die resolver.

**Zet geen forward-auth (Authentik-middleware) op deze router.** De monitor doet zelf het inloggen. Het pad
`/api/agent` wordt gebruikt door agents op andere locaties, en die kunnen niet via een browser inloggen: zij
lopen met een eigen token per locatie (zie `docs/agent.md`).

## Traefik op een andere machine

De labels uit `docker-compose.traefik.yml` werken alleen als Traefik op dezelfde Docker-host draait. Staat hij op een andere machine,
dan krijgt hij een los routebestand en houdt de monitor zijn eigen Traefik uit
[installatie.md](installatie.md). Voorbeeld: Traefik op `192.168.0.10`, de monitor op `192.168.0.20`.

**Volgorde:** zet eerst de login aan en voeg dan pas de route toe. Zonder login is iedereen die de pagina kan
openen beheerder.

**Op de monitor**, in `.env`:

```ini
MONITOR_HOST=monitor.voorbeeld.nl
PUBLIC_URL=https://monitor.voorbeeld.nl
OIDC_ISSUER=https://authentik.voorbeeld.nl/application/o/proxmox-monitor/
COMPOSE_FILE=docker-compose.yml:docker-compose.local.yml:docker-compose.lan.yml
```

In `server/.env`: `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET` en `SESSION_SECRET`.

Maak naast die bestanden `docker-compose.lan.yml`. Hij zet de monitor open op het netwerk, alleen voor de
machine met Traefik:

```yaml
services:
  traefik:
    ports:
      - "192.168.0.20:80:80"
  monitor:
    labels:
      - traefik.http.middlewares.alleenproxy.ipallowlist.sourcerange=192.168.0.10/32
      - traefik.http.routers.monitor.middlewares=alleenproxy
```

Start met `docker compose up -d --build`, **zonder** `-f`-opties: `COMPOSE_FILE` noemt de bestanden al. Zo werk
je later ook bij, na `git pull`.

**Op Traefik**, een bestand in de map van de *file provider*:

```yaml
http:
  routers:
    monitor:
      rule: "Host(`monitor.voorbeeld.nl`)"
      entryPoints: [websecure]
      service: monitor
      tls:
        certResolver: letsencrypt
  services:
    monitor:
      loadBalancer:
        servers:
          - url: http://192.168.0.20:80
```

Heeft het entrypoint al een standaard certificaat-resolver, dan mag het blok `tls` weg. Het verkeer tussen de
twee machines is gewoon http: doe dit alleen op een netwerk dat je vertrouwt.

## 3. Netwerktoegang van de container

De container moet uitgaand kunnen bereiken:

| Bestemming | Waarvoor en wanneer |
|---|---|
| Authentik | Op hetzelfde adres als de browser gebruikt (hij haalt zelf zijn tokens op en controleert de handtekening). Staat Authentik achter dezelfde Traefik, zorg dan dat dat adres vanuit de container werkt. |
| De Proxmox-API | Op poort 8006 van de server(s) die bewaakt worden. |
| De mailserver | Voor de meldingen (meestal poort 587 of 465), als je e-mail wil gebruiken. Je vult hem in op de pagina Instellingen. |
| De AI-server | Alleen als de [assistent](assistent.md) aan staat. |
| n8n | Alleen als de [webhook](n8n.md) gebruikt wordt. |
| Pushdiensten van de browsers | Google, Apple en Mozilla via https, alleen als pushmeldingen aan staan. |

Er komt niets binnen behalve via Traefik. De uitzondering is poort 8099 voor automatisch installeren: die moet
alleen bereikbaar zijn voor de nieuwe VM's, nooit vanaf internet.

## 4. Wat je doorgeeft aan wie de monitor installeert

| Gegeven | Hoe |
|---|---|
| Client ID | mag in een bericht |
| Client Secret | **niet** in een bericht of chat; via een wachtwoordmanager of persoonlijk |
| Issuer-adres | `https://<authentik>/application/o/proxmox-monitor/` |
| De vier Traefik-gegevens uit punt 2 | |

Het secret komt in `server/.env` op de host en staat nergens in de code of in het image.

De Proxmox-verbindingen en agent-tokens voeg je daarna in de browser toe (**Instellingen**, alleen voor
`monitor-admin`). Ze staan in het volume `monitor-data`, de geheimen versleuteld met de sleutel in het volume
`monitor-keys`. **Maak van beide een back-up**; zonder de sleutel moeten de geheimen opnieuw ingevuld worden.

## 5. Wat de monitor zelf nodig heeft van Proxmox

| Wat | Uitleg |
|---|---|
| Token | Een API-token met de rol `PVEAuditor` (alleen lezen) op pad `/`. Je vult het in op de pagina Instellingen, met het CA-certificaat van die Proxmox. |
| Tweede token | Alleen voor [AI-opdrachten](opdrachten.md), met rechten op een eigen pool. De eigenaar van die Proxmox maakt het aan. |
| Tag `always-on` | Voor VM's en containers die altijd moeten draaien. Zonder die tag komt er geen melding als ze uit staan, tenzij een meldregel elke VM volgt die uitgaat. |
| Tags `no-alerts` en `no-backup` | Halen een VM uit de meldingen of uit de back-upcontrole. |

## 6. Veiligheid in het kort

Alle gegevens (`/api/*`) vragen een login. Zonder login bereikbaar zijn alleen `/healthz`, het inloggen zelf
(`/auth/*`), de webpagina zonder gegevens, en deze adressen met een eigen sleutel:

| Adres | Sleutel en wat ermee kan |
|---|---|
| `/api/agent/*` | Een token per locatie, dat alleen voor die ene locatie kan melden. Je trekt het in door zijn regel te verwijderen. |
| `/api/screen` | Het token in de link van een tv-scherm, alleen kijken. |
| `/api/pair` | Een tv die op een code wacht; er gebeurt pas iets als een beheerder de code koppelt. |
| `/api/propose/…` | De `READ_KEY`; alleen voorstellen, niets goedkeuren. |
| `/mcp`, `/api/sites` en de grafieken eronder | De `READ_KEY`, alleen als die ingesteld is (zie [mcp.md](mcp.md)). |

| Onderwerp | Uitleg |
|---|---|
| Sessie | De sessie zit in een ondertekende cookie (HttpOnly, SameSite=Lax, Secure bij https, 8 uur). |
| Proxmox | Het token om uit te lezen kan niets wijzigen. Alleen met [AI-opdrachten](opdrachten.md) kan de monitor iets veranderen, en pas na goedkeuring door een beheerder. |
| Geheimen | Geheimen staan in `server/.env` op de host (dat bestand hoort nooit in git) of versleuteld in de database. De pagina Instellingen toont een bewaard geheim nooit meer, en stuurt het niet naar een ander adres. |
