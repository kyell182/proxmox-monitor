# Installeren en instellen

Van een lege Debian tot een monitor met alles erop. Kennis van de code is niet nodig. Deel 1 is nodig; alles
daarna kies je zelf, in de volgorde die je wil.

Kort afvinken wat er moet gebeuren: [checklist.md](checklist.md). Loopt iets mis: [problemen.md](problemen.md).

## Inhoud

| Deel | Onderwerp |
|---|---|
| [Overzicht](#overzicht) | Wat er draait en waar je iets instelt |
| **Deel 1: basis** | [1. Machine](#1-de-machine-klaarzetten) · [2. Docker](#2-docker-installeren) · [3. Ophalen](#3-de-monitor-ophalen-en-instellen) · [4. Starten](#4-starten) · [5. Openen](#5-openen-vanaf-je-pc) · [6. Proxmox-token](#6-in-proxmox-een-token-maken-dat-alleen-kan-lezen) · [7. Verbinding](#7-de-verbinding-toevoegen) |
| **Deel 2: voor anderen** | [8. Inloggen en https](#8-inloggen-en-https) |
| **Deel 3: functies** | [9. Tags](#9-tags-in-proxmox) · [10. Meldingen](#10-meldingen-per-e-mail) · [11. n8n](#11-webhook-en-n8n) · [12. Schermen](#12-schermen-voor-een-tv) · [13. Andere locaties](#13-andere-locaties-met-een-agent) · [14. Verkeer](#14-wie-met-wie-praat-op-de-kaart) · [15. Assistent](#15-vragen-stellen-in-de-webpagina) · [16. Claude](#16-vragen-stellen-via-claude-mcp) · [17. AI-opdrachten](#17-ai-opdrachten) · [18. Scripts](#18-scripts-in-containers) |
| **Deel 4: beheer** | [19. Bijwerken en back-up](#19-bijwerken-en-back-up) · [20. Alle instellingen](#20-alle-instellingen) · [21. Problemen](#21-werkt-het-niet) |

## Overzicht

```mermaid
flowchart LR
    B["Browser en tv"] --> T["Traefik<br/>(voordeur)"]
    AG["Agent op een<br/>andere locatie"] --> T
    T --> M["Monitor"]
    M --- D[("gegevens en sleutel")]
    M -- "alleen lezen" --> P[("Proxmox")]
    M -- "inloggen" --> A["Authentik"]
    M -- "mail" --> S["Mailserver"]
    M -- "webhook" --> N["n8n"]
    M -- "vragen" --> AI["AI-model"]
```

Alleen de monitor en Proxmox zijn nodig. De rest voeg je toe als je het wil gebruiken.

### Waar je iets instelt

```mermaid
flowchart TB
    E1[".env<br/>adres, login-adres, opstelling"] --> M["Monitor"]
    E2["server/.env<br/>geheimen en functies aan of uit"] --> M
    UI["Instellingen in de browser<br/>verbindingen, meldingen, mail, AI-model, schermen"] --> M
    PVE["Proxmox<br/>tokens, rechten en tags"] --> M
```

| Plek | Wanneer het geldt |
|---|---|
| `.env` en `server/.env` | Na `docker compose up -d` |
| **Instellingen** in de browser | Meteen |
| Tags en rechten in Proxmox | Binnen enkele minuten |

**Instellingen** zit rechtsboven onder de knop met het tandwiel, bij het kleurthema en uitloggen. Het tabblad
**Overzicht** toont wat aan en uit staat, en bij alles wat uit staat hoe je het aanzet.

Staat iets in beide bestanden (`PUBLIC_URL`, `OIDC_ISSUER`), dan wint bij Docker het bestand `.env`.

---

# Deel 1: basis

> **Let op:** na deel 1 is er nog **geen login**. Wie de pagina kan openen, is beheerder. Daarom luistert de
> monitor alleen op de machine zelf en open je hem via een SSH-tunnel.

## Wat je nodig hebt

| Nodig | Uitleg |
|---|---|
| Machine | Een Proxmox-server, of een andere machine, voor een kleine LXC of VM met **Debian 13**: 2 cores, 4 GB geheugen en 20 GB schijf is ruim genoeg. |
| Internet | Op die machine. |
| Je eigen pc | Een terminal met `ssh`. |

## 1. De machine klaarzetten

Maak in Proxmox een VM met Debian 13, of een LXC-container met het Debian 13-sjabloon.

| Instelling | Wat je doet |
|---|---|
| LXC | Zet vóór het starten onder **Options → Features** de vinkjes **nesting** en **keyctl** aan. Zonder die twee werkt Docker er niet in. |
| Vast IP-adres | Bij een LXC onder **Network**: *Static*, bijvoorbeeld `192.168.0.20/24`, met het adres van je router als gateway. Kies een adres buiten het DHCP-bereik van je router. |
| Start at boot | Zet dat aan onder **Options**, anders blijft de monitor uit na een herstart van Proxmox. |
| Gebruiker voor SSH | In een LXC kan `root` standaard niet met een wachtwoord inloggen. Maak daarom een gewone gebruiker: `adduser beheer`. |

Kies voor `root` een nieuw wachtwoord, niet dat van je Proxmox. Voer de commando's hieronder in de machine uit
als `root`.

## 2. Docker installeren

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

Zie je *Hello from Docker!*, dan is het goed.

## 3. De monitor ophalen en instellen

```sh
git clone https://github.com/kyell182/proxmox-monitor.git /opt/proxmox-monitor
cd /opt/proxmox-monitor
cp .env.example .env
cp server/.env.example server/.env
sed -i 's/^OIDC_ISSUER=.*/OIDC_ISSUER=/' .env server/.env
sed -i 's/^SOURCE=.*/SOURCE=none/' server/.env
echo "COMPOSE_FILE=docker-compose.yml:docker-compose.local.yml" >> .env
```

| Instelling | Wat ze doet |
|---|---|
| Login en bron | De login staat nu uit en de monitor begint leeg. Met `SOURCE=demo` toont hij verzonnen gegevens om rond te kijken. |
| `COMPOSE_FILE` | `COMPOSE_FILE` onthoudt welke bestanden bij deze opstelling horen. Daardoor werkt overal gewoon `docker compose ...`. |

## 4. Starten

```sh
docker compose up -d --build
docker compose ps
```

De eerste keer duurt dit een paar minuten. Bij `monitor` hoort na ongeveer een halve minuut `healthy` te staan.

## 5. Openen vanaf je pc

Zoek het adres van de machine met `ip -4 addr`. Open op **je eigen pc** een terminal en laat die openstaan:

```sh
ssh -L 8080:localhost:80 beheer@<adres-van-de-machine>
```

Bij de eerste keer vraagt SSH of je de vingerafdruk vertrouwt. Vergelijk die met de uitvoer van
`ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` in de machine zelf.

Ga in je browser naar **<http://monitor.localhost:8080>**. Je ziet een lege monitor met rechtsboven een
tandwiel; daaronder staat **Instellingen**.

## 6. In Proxmox een token maken dat alleen kan lezen

```mermaid
flowchart LR
    U["Gebruiker<br/>monitor@pve"] --> R["Recht PVEAuditor op /<br/>(alleen lezen)"]
    R --> T["API-token web<br/>zonder Privilege Separation"]
    T --> C["CA-certificaat<br/>kopiëren"]
```

Sneller met één commando, dat ook de rechten voor [stap 17](#17-ai-opdrachten) kan zetten:
[proxmox-rechten.md](proxmox-rechten.md). Met de hand, in de webinterface van de Proxmox die je wil volgen:

1. **Datacenter → Permissions → Users → Add**: gebruiker `monitor`, realm *Proxmox VE authentication server*.
   Typ alleen `monitor`, zonder `@pve`. Kies een willekeurig lang wachtwoord; je gebruikt het verder niet.
2. **Datacenter → Permissions → Add → User Permission**: path `/`, user `monitor@pve`, role **PVEAuditor**.
3. **Datacenter → Permissions → API Tokens → Add**: user `monitor@pve`, token id `web`, en **vink
   *Privilege Separation* uit**.
4. Kopieer het **secret** meteen. Proxmox toont het maar één keer.
5. Voer in de shell van de Proxmox-server uit en kopieer de hele uitvoer, met de regels `BEGIN` en `END`:

   ```sh
   cat /etc/pve/pve-root-ca.pem
   ```

## 7. De verbinding toevoegen

**Instellingen → Verbindingen → Verbinding toevoegen**.

| Veld | Invullen |
|---|---|
| Naam | bijvoorbeeld `Thuis` |
| Token-id | `monitor@pve!web` |
| Token-geheim | het secret uit stap 6 |
| Adres | `https://<adres-van-proxmox>:8006`: het adres van **Proxmox**, niet van de monitor (bij een cluster elke node op een eigen regel) |
| Certificaat van Proxmox | de uitvoer uit stap 6 |

Klik op **Verbinding testen** en dan op **Opslaan**. Na enkele seconden staat de locatie op de startpagina;
schijven en back-ups volgen iets later. De basis staat.

---

# Deel 2: voor anderen

## 8. Inloggen en https

Nodig voor meerdere gebruikers, voor agents van buitenaf en voor AI-opdrachten. Je hebt een **Traefik** (https)
en een **Authentik** of andere OpenID Connect-provider nodig, en een hostnaam die naar de machine wijst. Die
twee installeren valt buiten deze handleiding ([Traefik](https://doc.traefik.io/traefik/),
[Authentik](https://docs.goauthentik.io/)).

```mermaid
sequenceDiagram
    participant B as Browser
    participant M as Monitor
    participant A as Authentik
    B->>M: pagina openen
    M-->>B: ga eerst inloggen
    B->>A: naam en wachtwoord
    A-->>B: terug naar de monitor, met een code
    B->>M: code
    M->>A: code controleren
    A-->>M: wie het is en in welke groep
    M-->>B: sessie van 8 uur
```

| Groep in Authentik | Mag |
|---|---|
| `monitor-admin` | alles, ook instellingen en voorstellen goedkeuren |
| `monitor-viewer` | alleen kijken |

Wat er in Authentik en Traefik moet staan, ook als Traefik op een **andere machine** draait, staat in
[beheerder.md](beheerder.md). Draait Traefik op dezelfde machine, pas dan dit aan.

`.env` (vervang de regel `COMPOSE_FILE` die er al staat):

```ini
MONITOR_HOST=monitor.voorbeeld.nl
PUBLIC_URL=https://monitor.voorbeeld.nl
OIDC_ISSUER=https://authentik.voorbeeld.nl/application/o/proxmox-monitor/
TRAEFIK_NETWORK=proxy
TRAEFIK_ENTRYPOINT=websecure
TRAEFIK_CERTRESOLVER=letsencrypt
COMPOSE_FILE=docker-compose.yml:docker-compose.traefik.yml
```

`server/.env`: `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET` en `SESSION_SECRET` (maak die met
`openssl rand -base64 48`).

Stop de testopstelling en start de nieuwe:

```sh
docker compose -f docker-compose.yml -f docker-compose.local.yml down
docker compose up -d --build
```

Je instellingen blijven bewaard.

---

# Deel 3: functies

## 9. Tags in Proxmox

Zet ze in Proxmox bij een VM of container, of geef ze mee bij het aanmaken ([machines.md](machines.md#zelf-iets-aanmaken-met-het-formulier)).
Bij bestaande machines past de monitor ze alleen aan na een goedgekeurd voorstel.

| Tag | Gevolg |
|---|---|
| `always-on` | Moet altijd draaien; staat hij uit, dan is dat ernstig |
| `no-alerts` | Geeft nooit een melding |
| `no-backup` | Hoeft niet in een back-upjob |
| `maintenance` | Tijdelijk geen meldingen; het label blijft zichtbaar |
| `important` | Elk probleem telt als fout en wordt zonder wachttijd gemaild |
| `internet` | Van buitenaf bereikbaar: een ontbrekende back-up is een fout |
| `backup-daily` | Waarschuwt na twee dagen zonder gelukte back-up |
| `no-optimize` | Een AI stelt geen ander geheugen of andere cores voor |
| `until-2027-01-31` | Na die dag meldt de monitor dat de gast weg mag |
| `owner-jan` | Toont van wie de gast is |
| `no-monitor` | De monitor en de AI slaan de gast helemaal over; server en opslag tellen hem wel mee |
| `ai-protected` | Een AI kan er niet aan |
| `ai-no-delete` | De monitor en de AI verwijderen de machine niet |
| `ai-no-vlan` | Een AI wijzigt het VLAN niet |
| `ai-template` | Sjabloon dat een AI mag kopiëren |
| `ai-scripts` | Staat open voor scripts, zie [18](#18-scripts-in-containers) |
| een eigen tag, zoals `project-x` | Filteren op de kaart en in meldregels |

Bij tags maken hoofdletters niet uit: `AI-Protected` werkt als `ai-protected`. De monitor toont ze in kleine letters.

## 10. Meldingen per e-mail

1. **Instellingen → E-mail en webhook → E-mail**: vul de mailserver in en stuur een **testmail**. Bij Gmail:
   `smtp.gmail.com`, poort 587, met een *app-wachtwoord*.
2. **Instellingen → Meldingen → Meldregels**: vul bij de klaargezette regel een ontvanger in, of maak een
   regel uit een sjabloon. Een regel kiest **wat**, voor **welke locaties** en **tags**, naar **wie** en
   **na hoe lang**.
3. **Instellingen → Meldingen → Grenzen**: vanaf welk percentage geheugen en opslag "vol" zijn (standaard 90).

De knop in een mail opent het adres uit `PUBLIC_URL`.

### Sjablonen voor meldregels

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

### Wanneer er gemaild wordt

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

## 11. Webhook en n8n

Start een workflow bij een probleem of bij een voorstel dat wacht.

1. Maak in n8n een webhook met **Header Auth**, naam `X-Monitor-Secret`, en een geheim van minstens 16 tekens.
2. **Instellingen → E-mail en webhook → Webhook (n8n)**: vul adres en geheim in en stuur een **Proefbericht**.
3. Vink bij de gewenste meldregels **Ook naar de webhook (n8n)** aan.

`http://` mag alleen binnen het eigen netwerk. Klaargemaakte workflows en de berichten: [n8n.md](n8n.md).

### Pushmeldingen op telefoon of pc

Pushmeldingen staan standaard uit. Ze werken alleen als de monitor via **https** bereikbaar is.

1. Zet ze aan onder **Instellingen → E-mail en webhook → Pushmeldingen**.
2. Klik op elk toestel dat meldingen moet krijgen op **Meldingen op dit toestel** en sta ze toe. Op een iPhone zet je de
   monitor eerst op het beginscherm en open je hem van daaruit.
3. Vink bij een meldregel **Ook als pushmelding** aan.

Een melding loopt versleuteld via de pushdienst van de browser (Google, Apple of Mozilla). De monitor heeft daarvoor
internet naar buiten nodig. Alleen een beheerder kan een toestel aanmelden.

## 12. Schermen voor een tv

```mermaid
flowchart LR
    B["Beheerder maakt<br/>een scherm"] --> K["Tv opent /tv<br/>en toont een code"]
    K --> C["Beheerder typt de code<br/>bij Tv koppelen"]
    B --> L["Of: link kopiëren<br/>en in een browser openen"]
    N["Nieuwe link"] -. "de oude stopt" .-> C
    N -. "de oude stopt" .-> L
```

Een scherm kan alleen kijken, naar de gekozen locaties, zonder login en zonder knoppen.

### Een scherm maken

**Instellingen → Schermen → Scherm toevoegen**. Onder het formulier staat een **voorbeeld** zoals een tv het
toont; het echte scherm verandert pas na **Opslaan**.

| Instelling | Wat het doet |
|---|---|
| **Indeling** | **Automatisch**: de monitor schikt de onderdelen. **Zelf indelen**: je plaatst elk blok zelf. |
| **Wisselen na (seconden)** | Hoe lang een pagina blijft staan, zelf te kiezen van 5 tot 600. Bij automatisch kan ook **Alles tegelijk**. |
| **Grootte** | Alleen bij automatisch: hoe groot alles getekend wordt. |
| **Voor welk scherm** | Alleen bij zelf indelen: Full HD, 4K, monitor, breedbeeld of staand. |
| **Licht of donker**, **Kleurthema** | Elk scherm kiest zijn eigen uiterlijk. |
| **Rand vrijhouden** | Voor een tv die de randen van het beeld afsnijdt. |
| **Beweging op de lijnen** | Staat er een kaart op: stippen, kometen, datapakketjes, lichtbuis, puls of niets. Download en upload bewegen apart, met eigen kleuren; drukte is vergeleken met de drukste machine. Vakken kunnen pingen en vanaf een gekozen snelheid blijven branden. VLAN-lijnen houden hun VLAN-kleur. |
| **Paginanummer tonen** | De "2 van 3" op het scherm. |

Bij **automatisch** kies je daarnaast de onderdelen, de locaties en hoe ver de grafieken terugkijken (uur tot jaar).
Wisselt het scherm, dan wordt verdeeld wat niet op één pagina past: elke grafiek krijgt een eigen pagina, een lange
lijst machines loopt over meerdere pagina's en de kaart toont 16 machines per keer. **Alles tegelijk** zet alles
onder elkaar, wat vooral op een gewone monitor met een muis zin heeft.

### Zelf indelen

Je begint met wat er automatisch stond en werkt op het voorbeeld. De tv toont precies dat voorbeeld, ook als zijn
browser een andere schermmaat meldt.

| Wat je wil | Hoe |
|---|---|
| Verplaatsen en vergroten | Sleep een blok waar je wilt en trek aan een rand of hoek, zoals een venster. Blokken mogen over elkaar; wat je het laatst aanklikt ligt bovenop. Het kruisje haalt een blok weg. |
| Toevoegen | Kies bij **Blok toevoegen** wat erbij moet, ook een klok of een eigen tekst. |
| Instellen | Klik op een blok. Boven het voorbeeld kies je de locatie, bij grafieken wat en hoe ver terug, en de tekstgrootte. |
| Grootte van de inhoud | Met **Past in het kader** wordt alles zo groot als het blok. Een percentage is de grootste maat; wat dan niet past, wordt verkleind. Een lange lijst machines gaat over meerdere pagina's. |
| Welke machines | Bij de lijst met VM's en containers, de kaart en de grafieken vink je machines of tags aan. Niets aangevinkt is alles. Een grafiek toont dan het totaal, en met machines aangevinkt een lijn per machine (hooguit 8). |
| Kaart | Zoom in op het deel dat de tv moet tonen en versleep de kaders zoals in de gewone kaart; het scherm onthoudt beide. **Indeling herstellen** zet de kaders terug, **Hele kaart tonen** de uitsnede. De gewone kaart van een locatie heeft haar eigen indeling, in de browser. |
| Meer pagina's | Met **+ Pagina**. De tv wisselt ze af. |

### Een tv koppelen met een code

1. Open op de tv in de browser het adres van de monitor met `/tv` erachter, bijvoorbeeld
   `monitor.voorbeeld.be/tv`. De tv toont een code van 6 cijfers.
2. Ga op je pc of telefoon naar **Instellingen → Schermen**, klik bij het juiste scherm op **Tv koppelen** en typ de code.
3. De tv toont het scherm en onthoudt het, ook na uitzetten. Zet `/tv` als bladwijzer of startpagina.

Een code werkt één keer, tien minuten lang, en alleen een beheerder kan hem koppelen. Het aantal tv's is niet
begrensd; er kunnen wel maar 200 codes tegelijk wachten. Met **Nieuwe link** ontkoppel je alle tv's van een scherm:
ze tonen dan weer een code. Moet één tv een ander scherm tonen, open daar dan `/tv?nieuw`.

### De link gebruiken

Op een pc of monitor kan het ook zonder code: **Link kopiëren**, openen in de browser en op F11 drukken. Wie de link
heeft, kan de gegevens van de gekozen locaties zien. Behandel hem daarom als een wachtwoord. De monitor bewaart hem
versleuteld, zodat een beheerder hem opnieuw kan kopiëren. Een link van vóór die mogelijkheid blijft werken maar is
niet te kopiëren; maak daarvoor één keer een nieuwe.

### Zonder eigen achtergrond (bv. in LiveSaver)

Zet `?doorzichtig` vóór de `#` in de link, bijvoorbeeld `https://monitor.voorbeeld.be/?doorzichtig#scherm=…`. Het
scherm tekent dan geen eigen achtergrond: de kaarten en grafieken blijven, maar wat eronder ligt schijnt erdoor.
Zo gebruikt [LiveSaver](https://github.com/kyell182/live-screensaver) een scherm als achtergrond van zijn
schermbeveiliging (plugin *proxmox-monitor*, koppelen met de code zoals een tv).

### Welke browser op de tv

| Toestel | Wat je gebruikt |
|---|---|
| Smart-tv van Samsung of LG | De ingebouwde internetbrowser. |
| Android TV, Google TV, Chromecast met afstandsbediening | **TV Bro** uit de Play Store. |
| Chromecast zonder afstandsbediening | Op een pc de link in Chrome openen en het tabblad **casten**. De pc blijft aan. |

| Onderwerp | Wat je doet |
|---|---|
| Desktopmodus | Zet de browser op **desktopmodus** of automatisch. In tabletmodus is alles te groot en lijkt de tv te klein. |
| Beeldformaat | Zet bij de tv het beeldformaat op **Just Scan** of **Origineel** als de randen wegvallen. |
| Slaapstand | Zet de schermbeveiliging en de slaapstand uit, anders verdwijnt het scherm na een tijdje. |
| Altijd aan | Voor een scherm dat altijd aan moet staan kan **Fully Kiosk Browser** vanzelf starten en het scherm aan houden (betalend zonder watermerk). Niet met de monitor getest. |
| Na een update | Na een update van de monitor herlaadt een scherm zichzelf, binnen een minuut nadat de monitor weer draait. |

## 13. Andere locaties met een agent

Voor een netwerk waar de monitor niet bij kan, zoals een andere vestiging of een klant. De monitor moet dan via **https**
bereikbaar zijn ([8](#8-inloggen-en-https)).

```mermaid
flowchart LR
    subgraph locatie["Netwerk van de locatie"]
        P[("Proxmox")] -- "alleen lezen" --> A["Agent"]
    end
    A -- "https, alleen uitgaand" --> M["Monitor"]
```

1. Monitor: **Instellingen → Verbindingen → Agents**, vul een locatie-id in en klik **Token maken**.
2. Proxmox op de locatie: een alleen-lezen token, zoals in [6](#6-in-proxmox-een-token-maken-dat-alleen-kan-lezen).
3. Een machine op de locatie, met Docker ([2](#2-docker-installeren)):

```sh
git clone https://github.com/kyell182/proxmox-monitor.git /opt/proxmox-monitor
cd /opt/proxmox-monitor
cp agent.env.example agent.env      # MONITOR_URL, AGENT_TOKEN en PROXMOX_* invullen
mkdir certs                         # hierin pve-root-ca.pem van die Proxmox
docker compose -f docker-compose.agent.yml up -d --build
```

`PROXMOX_SITE_ID` moet gelijk zijn aan de locatie-id van het token. In de firewall hoeft niets open. Meer:
[agent.md](agent.md).
Daar staat ook hoe de agent, als je dat wil, goedgekeurde voorstellen op die locatie uitvoert, tot en met machines
maken en automatisch installeren. Alle instellingen van een agent (`agent.env`) staan daar, niet bij
[20](#20-alle-instellingen).

## 14. Wie met wie praat op de kaart

De Proxmox-API weet niet wie met wie praat. Een kleine teller **op de Proxmox-host** telt dat: alleen afzender
en ontvanger, nooit de inhoud.

Maak eerst een token onder **Instellingen → Verbindingen → Agents**, met de locatie-id van de verbinding.

```sh
scp host/flow_collector.py root@<proxmox>:/root/
ssh -t root@<proxmox> python3 /root/flow_collector.py install     # vraagt adres en token
```

Verwijderen: [agent.md](agent.md#verkeer-tussen-vms-en-containers-optioneel). Op een cluster zet je hem op elke
server.

## 15. Vragen stellen in de webpagina

Nodig is een AI-server met een OpenAI-compatibele API en een model dat **tool calling** kan.

```mermaid
flowchart LR
    V["Vraag"] --> M["Monitor"]
    M <--> AI["AI-model"]
    M -- "zoekt op wat het model vraagt" --> G["cijfers, zonder IP-adressen<br/>en serienummers"]
```

**Instellingen → AI**: vul adres, model en sleutel in, klik **Testen** en sla op. Herlaad daarna de pagina.

Liever in een bestand? Zet het in `server/.env` en voer `docker compose up -d` uit. Dan is het in de browser niet
meer te veranderen.

```ini
AI_URL=https://adres-van-de-ai-server/v1
AI_MODEL=naam-van-het-model
AI_KEY=de-sleutel
```

Bovenaan verschijnt de knop **Assistent**, voor beheerders. Meer: [assistent.md](assistent.md).

Met AI-opdrachten aan kan een tweede AI elk voorstel controleren, onder **Instellingen → AI** of met
`REVIEW_MODEL`: [opdrachten.md](opdrachten.md#controle-door-een-tweede-ai-mag-hoeft-niet).

## 16. Vragen stellen via Claude (MCP)

1. Maak een sleutel: `openssl rand -base64 48`.
2. Zet in `server/.env`: `READ_KEY=...` en voer `docker compose up -d` uit.
3. Koppel Claude aan `https://<monitor>/mcp` met die sleutel: [mcp.md](mcp.md).

Dezelfde sleutel laat ook andere programma's de gegevens lezen ([api.md](api.md)).

## 17. AI-opdrachten

Een AI zet iets klaar; er gebeurt pas iets als een beheerder op de knop drukt. Alleen mogelijk **met login**.

```mermaid
flowchart LR
    Q["Vraag aan de AI"] --> V["Voorstel<br/>(10 minuten geldig)"]
    V --> C{"Beheerder leest<br/>de kaart"}
    C -- "Goedkeuren" --> P["Uitgevoerd in Proxmox<br/>met een tweede token"]
    C -- "Afwijzen" --> N["niets"]
```

Wat de AI kan voorstellen:

| Onderwerp | Voorstellen |
|---|---|
| Nieuwe machines | containers, kopieën van sjablonen, VM's uit een cloud-image of vanaf een ISO (zelf of automatisch geïnstalleerd) |
| Bestaande machines | aan en uit, geheugen en processors, grotere schijf, ander VLAN, tags |
| Onderhoud | momentopname maken en terugzetten, back-up |
| Opruimen | eigen containers en VM's verwijderen |
| Overig | scripts, meldregels en grenzen |

1. **Proxmox:** maak de pool, de rol en het tweede token: [proxmox-handmatig.md](proxmox-handmatig.md#ai-opdrachten).
2. **Certificaat:** zet `pve-root-ca.pem` van die Proxmox in `server/certs/`.
3. **`server/.env`:**

```ini
ACTIONS_TOKEN_ID=ai-actions@pve!monitor
ACTIONS_TOKEN_SECRET=het-geheim
ACTIONS_PROXMOX_URL=https://<adres-van-proxmox>:8006
ACTIONS_POOL=ai
ACTIONS_STORAGE=local-lvm
ACTIONS_TEMPLATE_STORAGE=local
ACTIONS_BRIDGE=vmbr0
ACTIONS_BACKUP_STORAGE=
ACTIONS_VLANS=
```

Welke VLAN's de AI mag kiezen, vul je in bij `ACTIONS_VLANS` of onder **Instellingen → AI**
([uitleg](opdrachten.md#vlans-laten-wijzigen-mag-hoeft-niet)).

4. `docker compose up -d`, en vraag in de assistent bijvoorbeeld "maak een container met Debian 13".

Aan bestaande machines mag de AI alleen wat je er in Proxmox rechten voor geeft: machines in de pool `ai`, of
per machine ([uitleg](proxmox-handmatig.md#bestaande-machines-laten-beheren-mag-hoeft-niet)).

## 18. Scripts in containers

Zet `ACTIONS_SCRIPTS=on` in `server/.env`. Een AI kan dan een script voorstellen: bij een nieuwe container of VM, of
in een bestaande container die je zelf openzet. Het formulier heeft dan ook **Pakketten** en **Eigen script**. Het hele script staat op de kaart. **Lees het voor je goedkeurt.**

Een bestaande container openzetten:

1. **Instellingen → Verbindingen → Scripts in bestaande containers**: kies de container en kopieer de regel.
2. Plak die in de shell van de Proxmox-server die erbij staat. De regel ziet er zo uit:

```sh
pct exec <nummer> -- sh -c "mkdir -p /root/.ssh && echo '<publieke sleutel>' >> /root/.ssh/authorized_keys"
```

3. Geef de container in Proxmox de tag `ai-scripts`.

De container moet draaien, een SSH-server hebben en bereikbaar zijn voor de monitor.

---

# Deel 4: beheer

## 19. Bijwerken en back-up

Voer deze commando's uit in `/opt/proxmox-monitor`.

**Bijwerken**

```sh
git pull
docker compose up -d --build
```

Heb je locaties met een **agent**, werk die dan ook bij: dezelfde `git pull` op de machine van de agent, gevolgd door
`docker compose -f docker-compose.agent.yml up -d --build`. Een oudere agent blijft melden, maar nieuwe mogelijkheden
ontbreken dan op die locatie, zoals machines maken vanuit de monitor.
Maakt een agent zelf machines, gooi dan zijn volume `agent_data` niet weg.

Een **geïnstalleerde app** op een telefoon of pc hoef je niet opnieuw te installeren: sluit hem helemaal en open hem
weer. Alleen als het icoon of de naam veranderd is, kan het een dag duren. Op een iPhone of iPad verwijder je de app
daarvoor en zet je hem opnieuw op het beginscherm.

**Back-up** van de instellingen, de sleutel die de geheimen leest, de `.env`-bestanden en je [eigen installers](installers.md). Wie dit bestand
heeft, heeft ook je tokens.

```sh
docker run --rm -v proxmox-monitor_monitor-data:/data -v proxmox-monitor_monitor-keys:/keys -v \
  "$PWD":/backup debian:trixie-slim tar czf /backup/monitor-backup.tar.gz /data /keys /backup/.env \
  /backup/server/.env /backup/server/certs /backup/installers
```

**Terugzetten**, ook op een nieuwe machine na stap 1 tot 4:

```sh
docker compose stop monitor
docker run --rm -v proxmox-monitor_monitor-data:/data -v proxmox-monitor_monitor-keys:/keys -v \
  "$PWD":/backup debian:trixie-slim tar xzf /backup/monitor-backup.tar.gz -C /
docker compose up -d
```

## 20. Alle instellingen

### `.env`

| Naam | Betekenis |
|---|---|
| `COMPOSE_FILE` | Welke compose-bestanden samen de opstelling vormen |
| `MONITOR_HOST` | Hostnaam waarop Traefik de monitor aanbiedt |
| `AUTH_HOST` | Alleen voor een test met Authentik op dezelfde machine |
| `PUBLIC_URL` | Volledig adres in de browser |
| `OIDC_ISSUER` | Adres van de login; leeg = geen login |
| `PROXMOX_CA_NAME` | Bestandsnaam van het CA-certificaat in `server/certs/` |
| `TRAEFIK_NETWORK`, `TRAEFIK_ENTRYPOINT`, `TRAEFIK_CERTRESOLVER` | Voor een Traefik die al draait |

### `server/.env`

| Naam | Betekenis | Standaard |
|---|---|---|
| `SOURCE` | `none`, `proxmox` (de `PROXMOX_`-waarden) of `demo` | `demo` |
| `REFRESH_SECONDS` | Hoe vaak de stand gelezen wordt | 5 |
| `PROXMOX_URL`, `PROXMOX_TOKEN_ID`, `PROXMOX_TOKEN_SECRET`, `PROXMOX_SITE_ID`, `PROXMOX_SITE_NAME` | Een verbinding uit dit bestand, in plaats van uit de browser | |
| `PROXMOX_ALWAYS_ON_TAG` | Tag voor "moet altijd draaien" | `always-on` |
| `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET` | Van Authentik | |
| `OIDC_ADMIN_GROUP`, `OIDC_VIEWER_GROUP` | Namen van de groepen | `monitor-admin`, `monitor-viewer` |
| `SESSION_SECRET` | Ondertekent de sessie, minstens 32 tekens | |
| `READ_KEY` | Zet `/mcp` en lezen door programma's aan, minstens 32 tekens | uit |
| `AI_URL`, `AI_MODEL`, `AI_KEY` | De assistent; kan ook in de browser | uit |
| `REVIEW_MODEL`, `REVIEW_URL`, `REVIEW_KEY` | De [tweede AI](opdrachten.md#controle-door-een-tweede-ai-mag-hoeft-niet) die voorstellen controleert; kan ook in de browser. URL en sleutel leeg: die van `AI_URL` | uit |
| `REVIEW_MAX_ATTEMPTS` | Hoe vaak die mag afkeuren voor de AI moet stoppen, 1 tot 10; gaat voor op de browser | 3 |
| `ACTIONS_TOKEN_ID`, `ACTIONS_TOKEN_SECRET` | Tweede token; zet AI-opdrachten aan | uit |
| `ACTIONS_PROXMOX_URL`, `ACTIONS_CA_FILE` | Alleen als ze afwijken van de `PROXMOX_`-waarden | |
| `ACTIONS_POOL`, `ACTIONS_STORAGE`, `ACTIONS_TEMPLATE_STORAGE`, `ACTIONS_BRIDGE` | Waar nieuwe machines komen | `ai`, `local-lvm`, `local`, `vmbr0` |
| `ACTIONS_VM_SNIPPET`, `ACTIONS_IMAGE_STORAGE` | [Nieuwe VM's uit een cloud-image](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet): het bestand voor de guest agent en de opslag met beelden | geen scripts in VM's, `local` |
| `ACTIONS_BACKUP_STORAGE` | Opslag voor voorgestelde back-ups | geen back-ups |
| `INSTALL_URL` | Adres waarop een nieuwe VM de monitor bereikt, voor [automatisch installeren](machines.md#automatisch-installeren); vraagt ook `docker-compose.install.yml` | uit |
| `ACTIONS_MAX_MACHINES`, `ACTIONS_MAX_MEMORY_GB`, `ACTIONS_MAX_CORES`, `ACTIONS_MAX_DISK_GB`, `ACTIONS_MAX_PARALLEL` | [Grenzen](opdrachten.md#grenzen-en-controle-op-ruimte) per voorstel en machine, en hoeveel machines tegelijk; gaan voor op de browser | 20, 8, 4, 64, 1 |
| `ACTIONS_VLANS` | VLAN's die een AI mag kiezen, `0` voor geen VLAN; gaat voor op de browser | leeg |
| `ACTIONS_SCRIPTS` | `on` laat scripts voorstellen | uit |
| `ACTIONS_SCREEN_MODEL` | Experimenteel: een **model met vision** dat [vanaf een ISO installeert](machines.md#de-ai-laten-installeren-experimenteel) door het scherm te bedienen. Leeg = uit | leeg |
| `ACTIONS_EXERCISES` | Voor opleidingen en trainingen: `on` laat in het formulier [oefeningen met bewuste fouten](machines.md#oefeningen-met-bewuste-fouten-voor-opleidingen) toe | uit |
| `ACTIONS_SITE_ID` | Alleen als meer locaties dezelfde servernamen hebben | |

`DATA_DIR` en `ENCRYPTION_KEY_FILE` zet Docker zelf.

## 21. Werkt het niet?

Hieronder de problemen bij het installeren. Voor alles daarna, met schema's: [problemen.md](problemen.md).

Kijk eerst in het logboek: `docker compose logs monitor`.

| Wat je ziet | Oplossing |
|---|---|
| `docker run` geeft in een LXC een fout over rechten | Zet **nesting** en **keyctl** aan en herstart de container |
| De browser toont niets op `monitor.localhost:8080` | Staat de SSH-tunnel nog open? Gebruik precies dit adres |
| SSH meldt *REMOTE HOST IDENTIFICATION HAS CHANGED* | Vergelijk de vingerafdruk. Klopt die, wis dan de oude met `ssh-keygen -R <adres>` |
| Zonder login opent het adres op een ander toestel niets | Zo bedoeld, zie [8](#8-inloggen-en-https) |
| *404 page not found* | De monitor start nog; wacht een halve minuut |
| De monitor start niet na een wijziging in `.env` | Het logboek noemt de instelling die ontbreekt of niet klopt |
| *Verbinding testen* meldt een certificaatfout | Plak het hele CA-bestand en gebruik de naam of het IP van de Proxmox zelf |
| De locatie is leeg of toont weinig | Staat **PVEAuditor** op `/`, en is *Privilege Separation* uit? |
| Na inloggen "geen toegang" | Zit de gebruiker in `monitor-admin` of `monitor-viewer`? |
| Geen knop **Assistent** of **Voorstellen** | Kijk op **Instellingen → Overzicht** wat uit staat, en of je beheerder bent. Na het instellen van een model: herlaad de pagina |
| Op de tv is alles te groot of valt het buiten beeld | Zet de browser op desktopmodus, zie [12](#welke-browser-op-de-tv) |
| De tv toont weer een code | Er is een nieuwe link gemaakt of het scherm is verwijderd. Koppel opnieuw |
| Er komt geen mail | **Instellingen → E-mail en webhook** toont de laatste fout |
