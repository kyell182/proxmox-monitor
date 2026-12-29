# Proxmox Monitor

Een webpagina die Proxmox-servers op meerdere plaatsen in de gaten houdt, van een homelab thuis tot vestigingen en klanten.
Ze toont wat er draait, waarschuwt als er iets mis is en mailt de juiste persoon.

De monitor **leest alleen** uit Proxmox en verandert daar niets. De enige uitzondering zijn
[AI-opdrachten](docs/opdrachten.md): machines die een AI voorstelt, of die je in een formulier invult, om aan te
maken, aan of uit te zetten, aan te passen of (alleen zelf aangemaakte containers en VM's) te verwijderen. Die functie staat standaard uit en doet alleen iets na goedkeuring door een beheerder.

![Het overzicht met drie locaties en wat aandacht nodig heeft](docs/screenshots/overview.png)

*Alle screenshots tonen verzonnen locaties en cijfers.*

## Inhoud

| Onderwerp | Waar |
|---|---|
| Wat de monitor doet | [Wat het doet](#wat-het-doet) · [Hoe het in elkaar zit](#hoe-het-in-elkaar-zit) |
| Hoe het eruitziet | [Kaart, grafieken, hardware en schermen](#van-dichtbij) · [Voorbeeld van een bedrijf](#voorbeeld-een-bedrijf) |
| Meldingen per mail | [E-mailmeldingen](#e-mailmeldingen) · [Tags in Proxmox](#tags-in-proxmox) |
| Installeren vanaf een lege machine | [docs/installatie.md](docs/installatie.md) · [checklist](docs/checklist.md) |
| Er werkt iets niet | [docs/problemen.md](docs/problemen.md) |
| Even uitproberen | [Uitproberen](#uitproberen) |
| Echt in gebruik nemen | [Echt gebruiken](#echt-gebruiken) · [docs/beheerder.md](docs/beheerder.md) (Traefik en Authentik) |
| Een vestiging of klant koppelen | [docs/agent.md](docs/agent.md) |
| Vragen stellen via Claude | [docs/mcp.md](docs/mcp.md) |
| Vragen stellen in de webpagina | [docs/assistent.md](docs/assistent.md) |
| Machines laten aanmaken of beheren door een AI | [docs/opdrachten.md](docs/opdrachten.md) |
| Veiligheid en beperkingen | [Beveiliging](#beveiliging) · [Niet beschikbaar](#niet-beschikbaar) |
| Aan de code werken | [Waar staat wat](#waar-staat-wat) · [Ontwikkelen](#ontwikkelen) |

## Wat het doet

- **Overzicht** van elke locatie: servers, opslag, VM's en containers, met live cijfers en hoeveel processor,
  geheugen en schijf elk heeft.
- **Grafieken** van processor, geheugen, opslag en verkeer: het totaal, of per server, machine of opslag.
- **Aandachtspunten**: een server die weg is, een slechte schijf, een ZFS-pool die niet in orde is, volle
  opslag, een ontbrekende back-up, een certificaat dat verloopt.
- **Kaart** van elke locatie: welke gast aan welke brug en welk VLAN hangt, hoeveel verkeer er is, en
  eventueel wie met wie praat.
- **Hardware**: schijven met hun SMART-gegevens, ZFS-pools, back-upjobs en mislukte taken.
- **Meldingen per e-mail of als pushmelding**, met regels die je zelf maakt of uit een sjabloon kiest.
- **AI, als je dat wil**: vragen stellen in de webpagina of via Claude, en wijzigingen laten klaarzetten die een
  beheerder goedkeurt.
- **Machines maken met een formulier**: containers, VM's met pakketten, meerdere tegelijk met een eigen account
  per persoon, of vanaf een ISO, ook met een Ubuntu, Debian, Fedora, Rocky of Alma (of een [eigen installer](docs/installers.md)) die zichzelf installeert en meteen met een script wordt ingericht.
- **Koppelen met n8n**: een workflow starten bij een probleem of een wachtend voorstel ([docs/n8n.md](docs/n8n.md)).
- **Schermen** voor een tv of tweede monitor: zelf in te delen, per machine te kiezen en op de tv te koppelen met
  een code.
- **Inloggen** via Authentik (of een andere OpenID Connect-provider), met een beheerder en een kijker.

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

Een server op internet kan niet in een privénetwerk kijken. Op zo'n plaats draait een kleine **agent** in
het netwerk, die de cijfers naar buiten stuurt. In de firewall hoeft niets open, en het Proxmox-token verlaat
dat netwerk nooit. Wil je dat, dan voert de agent daar ook de voorstellen uit die een beheerder goedkeurt, tot en met machines maken als de locatie dat aanzet. Zie
[docs/agent.md](docs/agent.md).

## Van dichtbij

### Kaart

![Kaart van een locatie met twee servers, VLAN's en verkeer tussen gasten](docs/screenshots/map.png)

Wijs een blok aan voor de details; wat er niet bij hoort, vervaagt. Een lijn toont het VLAN en het verkeer (⇅, download en upload samen; aangewezen ↓ en ↑ apart):
hoe drukker, hoe dikker de lijn en hoe sneller de beweging erop (stippen, kometen, datapakketjes, lichtbuis of puls, met eigen kleuren). Je kan zoeken op naam, tag of adres, gasten
groeperen per VLAN of tag en uitgeschakelde verbergen.
Blokken kan je verslepen; de browser onthoudt de indeling. Een gast op meerdere VLAN's toont ze allemaal; een kaart met
`trunks=` in Proxmox heet **Trunk**. De paarse bogen tonen welke gasten met
elkaar praten; daarvoor is de optionele [teller](docs/agent.md) op de Proxmox-host nodig.

### Grafieken

![De grafiek Verloop met een aparte grafiek per machine en een tabel om te vergelijken](docs/screenshots/history.png)

- **Samen** tekent de gekozen lijnen in één grafiek, als aandeel van het geheel. **Apart** geeft elke server,
  machine of opslag een eigen grafiek onder het totaal, met een tabel die je op elke kolom kan sorteren.
- Kies een uur, dag, week, maand, jaar of een **eigen periode**. Slepen in een grafiek zoomt in; dubbelklikken
  of **Uitzoomen** toont een langere periode.
- Onder Processor kan **Wachten op schijf** erbij, onder Geheugen **Swap**.
- Je kiest zelf hoeveel lijnen je aanzet, elk in een eigen kleur. Bij veel machines vink je ze aan in een lijst met
  zoekveld, en boven 8 lijnen staan de cijfers in een tabel. Bij **Apart** staat de drukste vooraan.
- **Download als CSV** geeft de cijfers voor een rekenblad.

### Hardware

Een schijf wordt strenger beoordeeld dan haar eigen SMART-oordeel: onleesbare blokken tellen, ook als ze nog
`PASSED` zegt.

<img src="docs/screenshots/hardware.png" alt="Schijven, pools, back-ups en servergegevens van een locatie" width="640">

### Schermen

Elk scherm toont alleen wat je ervoor koos, zonder inloggen, menu of knoppen. Laat de monitor de onderdelen
schikken, of plaats elk blok zelf: verslepen en vergroten zoals een venster, voor het formaat van jouw tv. Een tv
koppel je door `/tv` te openen en de code over te typen; op een pc werkt ook de link. Een nieuwe link maakt de oude
ongeldig. Uitleg in [docs/installatie.md](docs/installatie.md#12-schermen-voor-een-tv).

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

Een regel bepaalt **wat** gemaild wordt, voor **welke locaties**, naar **wie** en **na hoe lang**.

Bij een nieuwe regel kan je beginnen met een sjabloon; alles blijft aanpasbaar.

| Sjabloon | Mailt bij | Wanneer |
|---|---|---|
| Ernstige problemen | server of meting weg, altijd-aan-VM uit, schijf of pool stuk | na 5 minuten |
| Schijven en pools | alles over schijven en pools | meteen |
| Back-ups | back-upjob uit, VM zonder back-up | na 1 dag |
| Raakt vol | geheugen of opslag vol | na 1 uur |
| VM gaat uit | elke VM die stopt (best met een tag erbij) | na 5 minuten |
| Alles | alle problemen die de pagina toont | na een kwartier |

De mail groepeert per locatie, zet bij elk probleem wat je kan doen en hoe lang het al duurt, en heeft met
login een knop naar de monitor.

<img src="docs/screenshots/alert-rules.png" alt="Twee meldregels, waarvan een beperkt tot een tag" width="640">

<img src="docs/screenshots/email.png" alt="Een mail met een ernstig probleem, een waarschuwing en een opgelost probleem" width="420">

Een probleem wordt één keer gemaild. Herstarten en korte haperingen blijven stil:

```mermaid
stateDiagram-v2
    state "Wachten" as Waiting
    state "Gemaild" as Mailed
    state "Weg, nog even afwachten" as Clearing
    [*] --> Waiting: probleem verschijnt
    Waiting --> [*]: weg voor de wachttijd om is
    Waiting --> Mailed: na de wachttijd nog aanwezig
    Mailed --> Clearing: probleem weg
    Clearing --> Mailed: toch terug
    Clearing --> [*]: 5 minuten weg, mail "opgelost"
```

Een locatie die niets meer meldt, telt haar problemen niet als opgelost. Een mail die niet vertrekt, wordt na
5 minuten opnieuw geprobeerd.

Elke SMTP-server werkt (STARTTLS of TLS). Bij Gmail heb je een *app-wachtwoord* nodig. Outlook.com en veel
Microsoft 365-mailboxen aanvaarden geen gewoon wachtwoord meer: ze kunnen de meldingen ontvangen, maar niet
versturen.

### Tags in Proxmox

De monitor leest deze tags. Je zet ze in Proxmox, of geeft ze mee als je een machine aanmaakt.

| Tag | Gevolg |
|---|---|
| `always-on` | Deze gast moet altijd draaien; staat hij uit, dan is dat ernstig. |
| `no-alerts` | Deze gast geeft nooit een melding. |
| `no-backup` | Deze gast hoeft niet in een back-upjob. |
| `maintenance` | Tijdelijk geen meldingen; het label blijft zichtbaar. |
| `important` | Elk probleem telt als fout en wordt zonder wachttijd gemaild. |
| `internet` | Van buitenaf bereikbaar: een ontbrekende back-up is een fout. |
| `backup-daily` | Waarschuwt na twee dagen zonder gelukte back-up. |
| `no-optimize` | Een AI stelt geen ander geheugen of andere cores voor. |
| `until-2027-01-31` | Na die dag meldt de monitor dat de gast weg mag. |
| `owner-jan` | Toont van wie de gast is. |
| `no-monitor` | De monitor en de AI slaan de gast helemaal over; server en opslag tellen hem wel mee. |
| een andere, zoals `project-x` | Een regel kan beperkt worden tot gasten met die tag. |

De tags waarmee je regelt wat een AI mag (`ai-protected`, `ai-no-delete`, `ai-no-vlan`, `ai-template` en `ai-scripts`) staan in
[docs/installatie.md](docs/installatie.md#9-tags-in-proxmox).

Een regel kan ook **elke** gast mailen die uitgaat. Wat al uit stond, wordt niet gemaild.

Een regel kan naast of in plaats van een mail ook een webhook aanroepen, bijvoorbeeld van n8n ([docs/n8n.md](docs/n8n.md)).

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

```sh
# server, in server/ (op Linux en macOS: .venv/bin/python)
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:create_app_from_environment --factory --port 8000 --timeout-graceful-shutdown 3

# webpagina, in web/
npm install
npm run dev          # http://localhost:5174
```

## Echt gebruiken

1. **In Proxmox**: maak een API-token met de rol `PVEAuditor` op `/`, voor de gebruiker en voor het token.
2. **In de monitor**: open *Instellingen* en voeg de verbinding toe met het CA-certificaat van die Proxmox.
   Het controleren van het certificaat kan niet uitgezet worden.
3. Voor een netwerk dat de monitor niet kan bereiken: maak daar een agent-token en start de
   [agent](docs/agent.md).
4. Achter een bestaande Traefik en Authentik: volg [docs/beheerder.md](docs/beheerder.md).

> Zonder `OIDC_ISSUER` is er geen login en is iedereen die de pagina kan openen beheerder. Dat is alleen
> bedoeld om op je eigen pc te testen.

## Beveiliging

- Proxmox wordt alleen gelezen. Het token om uit te lezen kan niets wijzigen.
- [AI-opdrachten](docs/opdrachten.md) gebruiken een tweede token dat alleen in een eigen pool mag werken, plus
  de machines die je er apart voor openzet. Zonder dat token kan de monitor niets veranderen.
- Een tweede AI kan elk voorstel
  [controleren](docs/opdrachten.md#controle-door-een-tweede-ai-mag-hoeft-niet); goedkeuren blijft mensenwerk.
- Geheimen die je in de browser invult, worden versleuteld bewaard, met een sleutel in een apart volume, en
  nooit meer getoond. **Maak van beide volumes een back-up.**
- Agents en schermen hebben eigen tokens, waarvan alleen een hash bewaard wordt. Een agent-token geldt alleen
  voor zijn eigen locatie; een schermtoken kan alleen kijken.
- Geheimen horen in `.env`-bestanden, die niet in git zitten.

## Waar staat wat

### Handleidingen

| Bestand | Voor wie en waarover |
|---|---|
| [docs/installatie.md](docs/installatie.md) | Van een lege Debian tot een werkende monitor, met back-up en problemen oplossen |
| [docs/checklist.md](docs/checklist.md) | Afvinklijst voor een schone installatie, per functie |
| [docs/problemen.md](docs/problemen.md) | Problemen oplossen, met schema's |
| [docs/beheerder.md](docs/beheerder.md) | De beheerder van een bestaande Traefik en Authentik |
| [docs/agent.md](docs/agent.md) | Een locatie in een ander netwerk koppelen, en de teller voor wie met wie praat |
| [docs/mcp.md](docs/mcp.md) | Claude vragen laten beantwoorden over de locaties (MCP) |
| [docs/api.md](docs/api.md) | De adressen voor andere programma's |
| [docs/n8n.md](docs/n8n.md) | Koppelen met n8n: webhook, gegevens lezen en iets voorstellen |
| [docs/assistent.md](docs/assistent.md) | De knop Assistent, met een eigen AI-model |
| [docs/opdrachten.md](docs/opdrachten.md) | Machines laten aanmaken of beheren: de AI stelt voor, een beheerder keurt goed |
| [docs/installers.md](docs/installers.md) | Een eigen installer toevoegen die vanzelf verloopt |
| [docs/voorstel-oefeningen.md](docs/voorstel-oefeningen.md) | Voorstel: oefeningen klaarzetten met AI, altijd met toestemming |
| [docs/studie-vm-installatie.md](docs/studie-vm-installatie.md) | Studie en plan: VM's laten aanmaken en installeren door een AI |
| [docs/screenshots/](docs/screenshots/) | De afbeeldingen van deze README |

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

## Ontwikkelen

```sh
# in server/
.venv\Scripts\python -m pytest

# in web/
npm test
npm run lint
npm run build
```

## Niet beschikbaar

- Temperatuur van processor en ventilatoren, en openstaande updates: het alleen-lezen token ziet die niet.
- Hoe vol de schijf **binnen** een VM is: Proxmox weet dat niet betrouwbaar. De opslag van de server zie je wel.
- Verbruik per processorkern: Proxmox bewaart alleen het totaal per server.
