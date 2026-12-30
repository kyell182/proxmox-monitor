# Functies aanzetten

Alles hier is optioneel en komt na het [installeren](installatie.md).

| Functie | Uitleg | Vraagt |
|---|---|---|
| [Tags](#tags-in-proxmox) | per machine zeggen wat telt | niets |
| [E-mail](#meldingen-per-e-mail) | een mail bij een probleem | een mailserver |
| [Webhook en push](#webhook-en-n8n) | n8n of een melding op je toestel | https voor push |
| [Schermen](#schermen-voor-een-tv) | een tv aan de muur | niets |
| Andere locaties | [agent.md](agent.md) | https |
| Wie met wie praat op de kaart | [teller op de host](agent.md#verkeer-tussen-vms-en-containers-optioneel) | root op de Proxmox-host |
| Vragen stellen in de webpagina | [assistent.md](assistent.md) | een AI-model met tool calling |
| Vragen stellen via Claude | [mcp.md](mcp.md) | `READ_KEY` |
| AI-opdrachten en nieuwe machines | [opdrachten.md](opdrachten.md) · [machines.md](machines.md) | login en een tweede token |
| Scripts in containers en VM's | [machines.md](machines.md#een-machine-meteen-laten-inrichten-scripts) | `ACTIONS_SCRIPTS=on` |

## Tags in Proxmox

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
| `ai-scripts` | Staat open voor scripts, zie [scripts](opdrachten.md#een-script-in-een-bestaande-container) |
| een eigen tag, zoals `project-x` | Filteren op de kaart en in meldregels |

Bij tags maken hoofdletters niet uit: `AI-Protected` werkt als `ai-protected`. De monitor toont ze in kleine letters.

## Meldingen per e-mail

Alles onder **Instellingen**.

| Stap | Waar | Wat je doet |
|---|---|---|
| 1 | **E-mail en webhook → E-mail** | mailserver invullen en een **testmail** sturen. Gmail: `smtp.gmail.com`, poort 587, met een *app-wachtwoord* |
| 2 | **Meldingen → Meldregels** | een ontvanger invullen bij de klaargezette regel, of een regel maken uit een sjabloon |
| 3 | **Meldingen → Grenzen** | vanaf welk percentage geheugen en opslag "vol" zijn (standaard 90) |

Een regel kiest **wat**, voor **welke locaties en tags**, naar **wie** en **na hoe lang**. De knop in een mail opent
het adres uit `PUBLIC_URL`.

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

## Webhook en n8n

Start een workflow bij een probleem of bij een voorstel dat wacht. Voorbeelden en berichten: [n8n.md](n8n.md).

1. Maak in n8n een webhook met **Header Auth**: naam `X-Monitor-Secret`, geheim van minstens 16 tekens.
2. Vul adres en geheim in onder **Instellingen → E-mail en webhook → Webhook (n8n)** en stuur een **Proefbericht**.
3. Vink bij een meldregel **Ook naar de webhook (n8n)** aan.

`http://` mag alleen binnen het eigen netwerk.

### Pushmeldingen op telefoon of pc

Standaard uit, en alleen als de monitor via **https** bereikbaar is.

1. Zet ze aan onder **Instellingen → E-mail en webhook → Pushmeldingen**.
2. Klik op elk toestel op **Meldingen op dit toestel**. Op een iPhone zet je de monitor eerst op het beginscherm.
3. Vink bij een meldregel **Ook als pushmelding** aan.

Een melding loopt versleuteld via de pushdienst van Google, Apple of Mozilla; de monitor heeft daarvoor internet
nodig. Alleen een beheerder kan een toestel aanmelden.

## Schermen voor een tv

Een scherm toont de gekozen locaties, zonder login en zonder knoppen.

| Wat je wil | Ga naar |
|---|---|
| Een scherm maken | [Maken](#een-scherm-maken) |
| Zelf de blokken plaatsen | [Zelf indelen](#zelf-indelen) |
| Het op een tv zetten | [Koppelen met een code](#een-tv-koppelen-met-een-code) of [met de link](#de-link-gebruiken) |
| Een tv die niet goed toont | [Browser op de tv](#welke-browser-op-de-tv) |

### Een scherm maken

**Instellingen → Schermen → Scherm toevoegen**. Onder het formulier staat een voorbeeld; het echte scherm verandert
pas na **Opslaan**.

| Instelling | Wat het doet |
|---|---|
| Indeling | **Automatisch** schikt de monitor; **Zelf indelen** doe je het |
| Wisselen na | 5 tot 600 seconden per pagina; bij automatisch ook **Alles tegelijk** |
| Grootte | alleen bij automatisch |
| Voor welk scherm | alleen bij zelf indelen: Full HD, 4K, monitor, breedbeeld of staand |
| Licht of donker, kleurthema | per scherm |
| Rand vrijhouden | voor een tv die de randen afsnijdt |
| Beweging op de lijnen | stippen, kometen, datapakketjes, lichtbuis, puls of niets |
| Paginanummer tonen | de "2 van 3" op het scherm |

Bij **Automatisch** kies je ook de onderdelen, de locaties en hoe ver de grafieken terugkijken. Wat niet op één
pagina past, wordt verdeeld:

| Onderdeel | Per pagina |
|---|---|
| Grafieken | één grafiek |
| Machinelijst | zo veel als past |
| Kaart | 16 machines |

### Zelf indelen

Je begint met de automatische indeling en werkt op het voorbeeld. De tv toont precies dat voorbeeld.

| Wat je wil | Hoe |
|---|---|
| Verplaatsen of vergroten | sleep het blok, of trek aan een rand of hoek. Het laatst aangeklikte ligt bovenop |
| Weghalen | het kruisje |
| Toevoegen | **Blok toevoegen**, ook een klok of eigen tekst |
| Instellen | klik op het blok: locatie, inhoud en tekstgrootte |
| Inhoud even groot als het blok | **Past in het kader** |
| Alleen bepaalde machines | vink machines of tags aan; niets is alles. Een grafiek toont hooguit 8 lijnen |
| Deel van de kaart | inzoomen en de kaders verslepen. **Indeling herstellen** en **Hele kaart tonen** zetten terug |
| Meer pagina's | **+ Pagina** |

### Een tv koppelen met een code

```mermaid
sequenceDiagram
    participant T as Tv
    participant M as Monitor
    participant B as Beheerder
    T->>M: opent /tv
    M-->>T: code van 6 cijfers
    B->>M: typt de code bij Tv koppelen
    M-->>T: sleutel voor dit scherm
    T->>M: haalt het scherm op, alleen lezen
```

1. Open op de tv het adres van de monitor met `/tv` erachter. De tv toont een code van 6 cijfers.
2. Klik op je pc bij **Instellingen → Schermen** op **Tv koppelen** en typ de code.
3. Zet `/tv` op de tv als startpagina. De tv onthoudt het scherm.

| Goed om te weten | |
|---|---|
| Een code | werkt één keer, tien minuten lang |
| Alle tv's ontkoppelen | **Nieuwe link** |
| Eén tv een ander scherm geven | open daar `/tv?nieuw` |

### De link gebruiken

Op een pc of monitor kan het zonder code: **Link kopiëren**, openen en F11 drukken. **Behandel de link als een
wachtwoord:** wie hem heeft, ziet de gekozen locaties.

Met `?doorzichtig` vóór de `#` heeft het scherm geen eigen achtergrond, bijvoorbeeld voor
[LiveSaver](https://github.com/kyell182/live-screensaver):

```
https://monitor.voorbeeld.be/?doorzichtig#scherm=…
```

### Welke browser op de tv

| Toestel | Gebruik |
|---|---|
| Smart-tv van Samsung of LG | de ingebouwde browser |
| Android TV, Google TV, Chromecast met afstandsbediening | **TV Bro** uit de Play Store |
| Chromecast zonder afstandsbediening | de link in Chrome op een pc en dan **casten** |

| Probleem of wens | Oplossing |
|---|---|
| Alles is te groot | browser op **desktopmodus** |
| De randen vallen weg | beeldformaat op **Just Scan** of **Origineel** |
| Het scherm gaat uit | schermbeveiliging en slaapstand uitzetten |
| Altijd aan | **Fully Kiosk Browser** (betalend zonder watermerk, niet met de monitor getest) |

Na een update van de monitor herlaadt een scherm vanzelf.
