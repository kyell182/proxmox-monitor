# Proxmox Monitor

Een webpagina die Proxmox-servers op meerdere plaatsen in de gaten houdt, van een homelab thuis tot vestigingen en klanten.
Ze toont wat er draait, waarschuwt als er iets mis is en mailt de juiste persoon.

De monitor **leest alleen** uit Proxmox en verandert daar niets. De enige uitzondering zijn
[AI-opdrachten](docs/opdrachten.md), die standaard uit staan en alleen iets doen na goedkeuring door een beheerder.

| Wat een voorstel kan | Van een AI, of uit het formulier |
|---|---|
| Aanmaken | nieuwe containers, VM's en kopieën |
| Aan of uit zetten | bestaande machines |
| Aanpassen | bestaande machines |
| Verwijderen | alleen containers en VM's die de monitor zelf aanmaakte |

![Het overzicht met drie locaties en wat aandacht nodig heeft](docs/screenshots/overview.png)

*Alle screenshots tonen verzonnen locaties en cijfers.*

## Aan de slag

| Wat je wil | Begin hier |
|---|---|
| Rondkijken met verzonnen gegevens | [Uitproberen](#uitproberen) |
| De monitor installeren | [Installatiehandleiding](docs/installatie.md), met de [checklist](docs/checklist.md) ernaast |
| Achter een bestaande Traefik en Authentik zetten | [Voor de beheerder](docs/beheerder.md) |
| Iets oplossen | [Problemen](docs/problemen.md) |

Alle handleidingen staan onder [Documentatie](#documentatie).

## Wat het doet

| Onderdeel | Wat je krijgt |
|---|---|
| Overzicht | Van elke locatie: servers, opslag, VM's en containers, met live cijfers en hoeveel processor, geheugen en schijf elk heeft. De tabel met machines is te sorteren en te filteren. |
| Grafieken | Van processor, geheugen, opslag en verkeer: het totaal, of per server, machine of opslag. |
| Aandachtspunten | Een server die weg is, een slechte schijf, een ZFS-pool die niet in orde is, volle opslag, een ontbrekende back-up, een certificaat dat verloopt. |
| Kaart | Van elke locatie: welke gast aan welke brug en welk VLAN hangt, hoeveel verkeer er is, en eventueel wie met wie praat. |
| Hardware | Schijven met hun SMART-gegevens, ZFS-pools, back-upjobs en mislukte taken. |
| Meldingen | Per e-mail of als pushmelding, met regels die je zelf maakt of uit een sjabloon kiest. |
| AI (als je dat wil) | Vragen stellen in de webpagina of via Claude, en wijzigingen laten klaarzetten die een beheerder goedkeurt. |
| Machines maken | Met een formulier: containers, VM's met pakketten, meerdere tegelijk met een eigen account per persoon, of vanaf een ISO, met Ubuntu Server, Debian, Fedora, Rocky, Alma of een [eigen installer](docs/installers.md) die zichzelf installeert en meteen met een script wordt ingericht. |
| n8n | Een workflow starten bij een probleem of een wachtend voorstel ([docs/n8n.md](docs/n8n.md)). |
| Schermen | Voor een tv of tweede monitor: zelf in te delen, per machine te kiezen en op de tv te koppelen met een code. |
| Inloggen | Via Authentik (of een andere OpenID Connect-provider), met een beheerder en een kijker. |

## Hoe het in elkaar zit

```mermaid
flowchart LR
    subgraph near["Netwerk dat de monitor kan bereiken"]
        P1[("Proxmox<br/>cluster of server")]
    end
    subgraph far["Ander netwerk: vestiging, klant"]
        P2[("Proxmox")] --- A["Agent"]
    end
    subgraph monitor["Monitor (één container)"]
        S["Server<br/>FastAPI"] --- DB[("SQLite<br/>geheimen versleuteld")]
    end
    P1 -- "API, alleen lezen" --> S
    A -- "HTTPS, alleen uitgaand" --> S
    S -- "live cijfers" --> B["Browser"]
    S -- "schermlink" --> TV["Tv of monitor"]
    S -- "SMTP" --> M["E-mail"]
    L["Authentik"] -. "inloggen" .- S
```

Een server op internet kan niet in een privénetwerk kijken. Op zo'n plaats draait een kleine **agent** in het
netwerk, die de cijfers naar buiten stuurt. In de firewall hoeft niets open, en het Proxmox-token verlaat dat
netwerk nooit.

Wil je dat, dan voert de agent daar ook goedgekeurde voorstellen uit, tot en met machines maken als de locatie dat
aanzet. Zie [docs/agent.md](docs/agent.md).

## Van dichtbij

### Kaart

![Kaart van een locatie met twee servers, VLAN's en verkeer tussen gasten](docs/screenshots/map.png)

| Op de kaart | Wat je ziet of doet |
|---|---|
| Aanwijzen | De details van een blok; wat er niet bij hoort, vervaagt. |
| Lijn | Het VLAN en het verkeer (⇅ is download en upload samen; aangewezen ↓ en ↑ apart). |
| Drukte | Hoe drukker, hoe dikker de lijn en hoe sneller de beweging. |
| Beweging | Stippen, kometen, datapakketjes, lichtbuis of puls, met eigen kleuren. |
| Zoeken | Op naam, tag of adres. |
| Groeperen | Per VLAN of tag; uitgeschakelde gasten kun je verbergen. |
| Verslepen | De browser onthoudt de indeling. |
| Meerdere VLAN's | Een gast toont ze allemaal; een kaart met `trunks=` in Proxmox heet **Trunk**. |
| Paarse bogen | Welke gasten met elkaar praten. Nodig: de [teller](docs/agent.md) op de Proxmox-host. |

### Grafieken

![De grafiek Verloop met een aparte grafiek per machine en een tabel om te vergelijken](docs/screenshots/history.png)

| Wat | Hoe het werkt |
|---|---|
| Samen of apart | **Samen** tekent de gekozen lijnen in één grafiek, als aandeel van het geheel. **Apart** geeft elke server, machine of opslag een eigen grafiek onder het totaal, met een tabel die je op elke kolom kan sorteren. |
| Periode | Kies een uur, dag, week, maand, jaar of een **eigen periode**. Slepen in een grafiek zoomt in; dubbelklikken of **Uitzoomen** toont een langere periode. |
| Extra lijnen | Onder Processor kan **Wachten op schijf** erbij, onder Geheugen **Swap**. |
| Lijnen kiezen | Je kiest zelf hoeveel lijnen je aanzet, elk in een eigen kleur. Bij veel machines vink je ze aan in een lijst met zoekveld, en boven 8 lijnen staan de cijfers in een tabel. Bij **Apart** staat de drukste vooraan. |
| Exporteren | **Download als CSV** geeft de cijfers voor een rekenblad. |

### Hardware

Een schijf wordt strenger beoordeeld dan haar eigen SMART-oordeel: onleesbare blokken tellen, ook als ze nog
`PASSED` zegt.

<img src="docs/screenshots/hardware.png" alt="Schijven, pools, back-ups en servergegevens van een locatie" width="640">

### Schermen

Elk scherm toont alleen wat je ervoor koos, zonder inloggen, menu of knoppen. Laat de monitor de onderdelen
schikken, of plaats elk blok zelf voor het formaat van jouw tv.

Een tv koppel je door `/tv` te openen en de code over te typen; op een pc werkt ook de link. Een nieuwe link maakt
de oude ongeldig. Uitleg in [docs/functies.md](docs/functies.md#schermen-voor-een-tv).

![Een tv-scherm met de locaties en hun servers](docs/screenshots/tv-screen.png)

## Voorbeeld: een bedrijf

Een verzonnen bedrijf met drie servers, 33 VM's en containers en zes VLAN's.

![Overzicht met zes problemen, het ernstigste bovenaan](docs/screenshots/bedrijf-overzicht.png)

| Kaart per VLAN | Kaart per tag |
|---|---|
| <img src="docs/screenshots/bedrijf-kaart-vlan.png" alt="Drie servers met hun gasten in een vak per VLAN" width="420"> | <img src="docs/screenshots/bedrijf-kaart-tag.png" alt="Dezelfde servers met hun gasten in een vak per tag, uitgeschakelde verborgen" width="240"> |

**Zoeken:** `erp-db` komt in beeld, samen met de machines waarmee het praat.

![De kaart ingezoomd op erp-db, de rest is vervaagd](docs/screenshots/bedrijf-zoeken.png)

**Een server aanwijzen:** alleen wat bij die server hoort blijft helder.

<img src="docs/screenshots/bedrijf-server.png" alt="Server pve-02 met zijn kaartje en zijn gasten, de andere servers vervaagd" width="640">

**Hardware:** een schijf met vervangen blokken, een bijna volle back-uppool en twee VM's zonder back-up.

<img src="docs/screenshots/bedrijf-hardware.png" alt="Schijven, pools en back-ups van het bedrijf" width="640">

## E-mailmeldingen

Een meldregel bepaalt wat gemaild wordt, voor welke locaties en tags, naar wie en na hoe lang. Een probleem wordt
één keer gemaild, met een tweede mail als het opgelost is. Instellen:
[functies](docs/functies.md#meldingen-per-e-mail). Met [tags in
Proxmox](docs/functies.md#tags-in-proxmox) zeg je per machine wat telt.

<img src="docs/screenshots/alert-rules.png" alt="Twee meldregels, waarvan een beperkt tot een tag" width="640">

<img src="docs/screenshots/email.png" alt="Een mail met een ernstig probleem, een waarschuwing en een opgelost probleem" width="420">

## Uitproberen

De demo werkt met verzonnen gegevens en zonder inloggen.

### Met Docker

```sh
cp .env.example .env
cp server/.env.example server/.env
```

Laat in **beide** bestanden `OIDC_ISSUER=` leeg, en houd `SOURCE=demo` in `server/.env`. Daarna:

```sh
docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build
```

Open <http://monitor.localhost>.

### Zonder Docker

Nodig: Python 3.14 en Node 24.

De server, in `server/` (op Linux en macOS: `.venv/bin/python`):

```sh
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:create_app_from_environment --factory --port 8000 --timeout-graceful-shutdown 3
```

De webpagina, in `web/`, op http://localhost:5174:

```sh
npm install
npm run dev
```

## Echt gebruiken

De stappen staan in de [installatiehandleiding](docs/installatie.md). In het kort:

1. **In Proxmox:** een API-token dat alleen kan lezen, met [één script](docs/proxmox-rechten.md) of
   [met de hand](docs/installatie.md#6-token-in-proxmox).
2. **In de monitor:** onder *Instellingen* de verbinding toevoegen, met het CA-certificaat van die Proxmox. Het
   controleren van het certificaat kan niet uitgezet worden.
3. **Netwerk dat de monitor niet bereikt:** daar een [agent](docs/agent.md) starten.
4. **Voor anderen openstellen:** [inloggen en https](docs/installatie.md#8-inloggen-en-https).

> Zonder `OIDC_ISSUER` is er geen login en is iedereen die de pagina kan openen beheerder. Dat is alleen
> bedoeld om op je eigen pc te testen.

## Beveiliging

| Onderwerp | Bescherming |
|---|---|
| Lezen | Proxmox wordt alleen gelezen. Het token om uit te lezen kan niets wijzigen. |
| Wijzigen | [AI-opdrachten](docs/opdrachten.md) gebruiken een tweede token dat alleen in een eigen pool mag werken, plus de machines die je er apart voor openzet. Zonder dat token kan de monitor niets veranderen. |
| Controle | Een tweede AI kan elk voorstel [controleren](docs/opdrachten.md#controle-door-een-tweede-ai-mag-hoeft-niet); goedkeuren blijft mensenwerk. |
| Geheimen | Geheimen die je in de browser invult, worden versleuteld bewaard, met een sleutel in een apart volume, en nooit meer getoond. **Maak van beide volumes een back-up.** |
| Tokens | Agents en schermen hebben eigen tokens, waarvan alleen een hash bewaard wordt. Een agent-token geldt alleen voor zijn eigen locatie; een schermtoken kan alleen kijken. |
| Git | Geheimen horen in `.env`-bestanden, die niet in git zitten. |

## Documentatie

| Installeren en beheren | |
|---|---|
| [Installeren en instellen](docs/installatie.md) | Van een lege Debian tot een werkende monitor, met back-up |
| [Functies](docs/functies.md) | Tags, meldingen en tv-schermen, en waar de rest staat |
| [Instellingen](docs/instellingen.md) | Elke regel in `.env` en `server/.env` |
| [Checklist](docs/checklist.md) | Afvinklijst voor een schone installatie, per functie |
| [Problemen oplossen](docs/problemen.md) | Per soort probleem, met schema's |
| [Traefik en Authentik](docs/beheerder.md) | Voor de beheerder van een bestaande opstelling |
| [Andere locaties](docs/agent.md) | De agent, en de teller voor wie met wie praat |

| Machines en AI | |
|---|---|
| [AI-opdrachten](docs/opdrachten.md) | Voorstellen, goedkeuren, grenzen en controle |
| [Nieuwe machines](docs/machines.md) | Formulier, cloud-images, ISO's, automatisch installeren en scripts |
| [Rechten in Proxmox](docs/proxmox-rechten.md) | Alles aanmaken met het script |
| [Rechten met de hand](docs/proxmox-handmatig.md) | Dezelfde stappen opdracht per opdracht, en wat elk recht doet |
| [Eigen installers](docs/installers.md) | Een systeem toevoegen dat zichzelf installeert |
| [Assistent](docs/assistent.md) | Vragen stellen in de webpagina met een eigen AI-model |

| Koppelingen | |
|---|---|
| [MCP](docs/mcp.md) | Claude vragen laten beantwoorden over de locaties |
| [API](docs/api.md) | De adressen voor andere programma's |
| [n8n](docs/n8n.md) | Webhook, gegevens lezen en iets voorstellen |

Ontwerpnotities, niet nodig om de monitor te gebruiken: [docs/achtergrond/](docs/achtergrond/).

## Bestanden

### Instellen en starten

| Bestand | Waarvoor |
|---|---|
| [.env.example](.env.example) | Adressen en namen voor Docker; kopieer naar `.env` |
| [server/.env.example](server/.env.example) | Instellingen van de monitor, waaronder de login; kopieer naar `server/.env` |
| [agent.env.example](agent.env.example) | Instellingen van een agent; kopieer naar `agent.env` |
| [docker-compose.yml](docker-compose.yml) | De monitor zelf; altijd samen met een van de twee hieronder |
| [docker-compose.local.yml](docker-compose.local.yml) | Testen op één machine, met een eigen Traefik |
| [docker-compose.traefik.yml](docker-compose.traefik.yml) | Achter een Traefik die al draait, met https |
| [docker-compose.install.yml](docker-compose.install.yml) | Erbij voor automatisch installeren (poort 8099) |
| [docker-compose.agent.yml](docker-compose.agent.yml) | Een agent op een andere locatie |
| [docker-compose.agent.install.yml](docker-compose.agent.install.yml) | Erbij voor automatisch installeren op die locatie |
| [Dockerfile](Dockerfile) · [Dockerfile.agent](Dockerfile.agent) | De images van de monitor en de agent |

### Code

| Map of bestand | Inhoud |
|---|---|
| [server/main.py](server/main.py) | Startpunt van de server |
| [server/proxmox/](server/proxmox/) | Proxmox uitlezen |
| [server/sites/](server/sites/) | Het model van een locatie en de live stand |
| [server/attention/](server/attention/) | De regels die bepalen wat een probleem is |
| [server/alerts/](server/alerts/) | Meldregels en e-mail |
| [server/webhook/](server/webhook/) | Meldingen naar n8n |
| [server/push/](server/push/) | Pushmeldingen op telefoon of pc |
| [server/hardware/](server/hardware/) | Schijven, ZFS-pools en back-ups |
| [server/history/](server/history/) | Cijfers van het verleden voor de grafieken |
| [server/connections/](server/connections/) | Proxmox-verbindingen die je in de browser toevoegt |
| [server/reports/](server/reports/) · [server/agent/](server/agent/) | Meldingen ontvangen · het programma dat ze stuurt |
| [server/screens/](server/screens/) | Links voor tv en tweede scherm |
| [server/assistant/](server/assistant/) · [web/src/assistant/](web/src/assistant/) | De assistent in de webpagina |
| [server/actions/](server/actions/) · [web/src/proposals/](web/src/proposals/) · [web/src/ai-panel/](web/src/ai-panel/) | AI-opdrachten: voorstel, goedkeuring en aanmaken |
| [server/remote/](server/remote/) | Voorstellen voor een locatie met een agent |
| [server/actions/install/](server/actions/install/) · [installers/](installers/) | Automatisch installeren: de meegeleverde en je eigen installers |
| [server/review/](server/review/) | De tweede AI die elk voorstel controleert |
| [server/mcp_endpoint/](server/mcp_endpoint/) | Vragen van Claude beantwoorden (`/mcp`) |
| [server/auth/](server/auth/) | Inloggen en rollen |
| [server/tests/](server/tests/) | Tests van de server |
| [web/src/App.tsx](web/src/App.tsx) | Startpunt van de webpagina |
| [web/src/sites/](web/src/sites/) | Overzicht en de pagina van een locatie |
| [web/src/map/](web/src/map/) | De kaart |
| [web/src/hardware/](web/src/hardware/) · [web/src/history/](web/src/history/) | Tabblad Hardware · grafieken |
| [web/src/settings/](web/src/settings/) | Pagina Instellingen |
| [web/src/screens/](web/src/screens/) | Weergave op een tv |
| [host/flow_collector.py](host/flow_collector.py) | De teller op een Proxmox-host |
| [host/proxmox-rights.sh](host/proxmox-rights.sh) | Zet de rechten in Proxmox |

## Ontwikkelen

In `server/`:

```sh
.venv\Scripts\python -m pytest
```

In `web/`:

```sh
npm test
npm run lint
npm run build
```

## Niet beschikbaar

| Niet beschikbaar | Waarom |
|---|---|
| Temperatuur, ventilatoren en updates | Het alleen-lezen token ziet die niet. |
| Schijf binnen een VM | Proxmox weet niet betrouwbaar hoe vol ze is. De opslag van de server zie je wel. |
| Verbruik per processorkern | Proxmox bewaart alleen het totaal per server. |

## Licentie

[MIT](LICENSE): vrij te gebruiken en aan te passen, zonder garantie.
