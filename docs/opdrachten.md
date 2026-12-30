# AI-opdrachten met goedkeuring

Vraag een AI om iets klaar te zetten, in de assistent van de webpagina ([assistent.md](assistent.md)) of via
MCP ([mcp.md](mcp.md)). De AI doet een **voorstel**. Er gebeurt pas iets als een beheerder in de webpagina op
**Goedkeuren en uitvoeren** klikt.

Voorbeelden:

- "Maak 3 containers met Debian 13, 2 GB geheugen en 16 GB schijf, namen web."
- "Zet 12 keer het sjabloon linux-basis klaar voor de testomgeving."
- "Een testserver op VLAN 30, nog niet starten."
- "Maak 2 containers met Debian 13 en installeer nginx." (met scripts aan)
- "Zet test-01 aan."
- "Geef web 2 GB geheugen."
- "Zet test-01 op VLAN 10."
- "Verwijder test-01 en test-02."

> **Op een echte Proxmox beproefd:** containers en VM's maken (ook meerdere tegelijk), automatisch installeren,
> scripts, een momentopname maken en terugzetten, een schijf vergroten, een sjabloon kopiëren, verwijderen en een
> locatie met een agent.

## Wat de AI kan voorstellen

| Voorstel | Wat de AI mag kiezen |
|---|---|
| Nieuwe containers | besturingssysteem, aantal, naam, geheugen, processors, schijf, VLAN, starten |
| [Nieuwe Linux-VM's](#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet) | beeld, aantal, naam, geheugen, processors, schijf, VLAN, starten, script |
| [Lege VM's om zelf te installeren](#zelf-installeren-vanaf-een-iso) (alleen via het formulier) | ISO, aantal, naam, geheugen, processors, schijf, VLAN, starten |
| [Linux dat zichzelf installeert](#automatisch-installeren) (alleen via het formulier) | ISO, aantal, naam, geheugen, processors, schijf, VLAN, toetsenbord |
| Kopieën van een sjabloon (VM of container) | sjabloon, aantal, naam, geheugen, processors, starten |
| Bestaande machines aan of uit | starten, netjes afsluiten, herstarten, hard uitzetten |
| Instellingen van een bestaande machine | geheugen en processors (op de kaart: oud → nieuw) |
| Machines verwijderen | alleen containers en VM's die de monitor zelf aanmaakte en die uit staan |
| [VLAN van bestaande machines](#vlans-laten-wijzigen-mag-hoeft-niet) | de machines en een VLAN uit de toegelaten lijst, of geen VLAN |
| Tags van bestaande machines | toevoegen en weghalen; een tag die met `ai-` begint alleen toevoegen |
| Momentopname (snapshot) | welke machines en de naam; verwijderen niet |
| Terugzetten naar een momentopname | de machine en een momentopname die er al is |
| Nu een back-up maken | welke machines; de opslag komt uit de instellingen, oudere back-ups blijven staan |
| Grotere schijf | de machine en de nieuwe grootte (alleen de systeemschijf, hoogstens de [schijfgrens](#grenzen-en-controle-op-ruimte) erbij) |
| [Script in een bestaande container](#een-script-in-een-bestaande-container) | het script, voor één container die jij hebt opengezet |
| [Meldregel toevoegen of wijzigen](#meldregels-en-grenzen) | naam, soorten problemen, locaties, tags, wachttijd, mail en webhook |
| Grenzen voor meldingen | vanaf welk percentage geheugen en opslag "vol" zijn |

De opslag en de netwerkbrug komen uit de instellingen, niet van de AI.

## Grenzen en controle op ruimte

Hoeveel in één voorstel kan, stelt een beheerder in onder **Instellingen → AI**:

| Grens | Standaard | Hoogst instelbaar |
|---|---|---|
| Machines per voorstel | 20 | 200 |
| Geheugen per machine | 8 GB (minstens 128 MB) | 1024 GB |
| Processors per machine | 4 | 128 |
| Schijf per machine, ook hoeveel een schijf in één keer groeit | 64 GB | 4096 GB |
| Machines tegelijk aanmaken | 1 | 20 |

Vastzetten kan in `server/.env` met `ACTIONS_MAX_MACHINES`, `ACTIONS_MAX_MEMORY_GB`, `ACTIONS_MAX_CORES`,
`ACTIONS_MAX_DISK_GB` en `ACTIONS_MAX_PARALLEL`; de app toont ze dan alleen nog. Een AI kan de grenzen niet
veranderen.

**Tegelijk aanmaken** bepaalt hoeveel nieuwe machines van één voorstel naast elkaar worden ingericht of
geïnstalleerd. Met gewone harde schijven is 1 of 2 het snelst; op een server met SSD's kan 5 tot 10. Een
rekenvoorbeeld: 20 VM's van elk 15 minuten duren één voor één 5 uur, met 5 tegelijk ongeveer 1 uur, als de
schijven dat aankunnen. Het nummer van elke machine wordt wel na elkaar uitgedeeld. Mislukt er een, dan maken de
bezige machines hun werk af en begint er geen nieuwe.

Los daarvan controleert de monitor bij nieuwe containers, VM's en kopieën of het past. Hij doet dat bij het voorstel en
opnieuw vóór elke machine:

- **Geheugen:** machines die starten moeten passen in het vrije geheugen van de server, met 10% over voor de
  server zelf.
- **Schijf** (niet bij kopieën): de schijven samen moeten passen op de opslag, met 10% over.
- Krijgen alle machines samen meer geheugen dan de server heeft, dan staat er een waarschuwing op de kaart.

Een kopie waarbij de AI geen geheugen of processors noemt, telt met die van het sjabloon: ook dat moet binnen de
grenzen blijven.

Past het niet, dan komt er geen voorstel. Raakt de server tijdens het aanmaken vol, dan stopt de reeks. Dit werkt
alleen als het token het geheugen van de server mag zien (de regel met `/nodes` in [1](#1-in-proxmox)). De
processorbelasting wordt niet gecontroleerd.

Dit gaat over de Proxmox die de monitor zelf bereikt. Voor een locatie met een agent staat het in
[agent.md](agent.md#voorstellen-uitvoeren-op-de-locatie-optioneel).

## Controle door een tweede AI (mag, hoeft niet)

Een tweede, liefst sterker model kijkt elk voorstel na voor een beheerder het te zien krijgt om goed te keuren.

```mermaid
flowchart LR
    A[AI 1 stelt voor] --> B{AI 2 controleert}
    B -->|goed of twijfel| C[Beheerder drukt op de knop] --> D[Uitvoeren]
    B -->|afgekeurd| E[Niets klaargezet, AI 1 krijgt de reden]
    E -->|zolang er pogingen over zijn| A
```

**Waarop gecontroleerd wordt**

| Criterium | Vraag |
|---|---|
| Klopt met de vraag | doet het voorstel wat gevraagd is, niet meer en niet minder? |
| Juiste machines | geen machine die niet bedoeld is? |
| Impact | gaat er data verloren of valt er een dienst uit, en was dat gevraagd? |
| Script: gevaarlijke opdrachten | wissen, downloaden en meteen uitvoeren, onbekende bronnen? |
| Script: toegang | nieuwe gebruikers of sleutels, wachtwoorden, firewall uit, poorten open? |
| Netwerk | een ander VLAN of anders bereikbaar dan bedoeld? |
| Verdachte tekst | tekst in namen of scripts die de controle probeert te sturen? |
| Eigen regels | alleen als je er zelf hebt ingevuld, bijvoorbeeld "Nooit poort 23 openzetten" |

Elk criterium krijgt **goed**, **twijfel** of **afgekeurd** met een korte reden; het slechtste telt voor het geheel.
De kaart toont het oordeel. Een afgekeurd voorstel staat als **Afgekeurd door controle** in de lijst en niemand kan
het goedkeuren.

**Aanzetten:** **Instellingen → AI → Controle door een tweede AI**. Vink de controle aan, vul het model in, klik
**Testen** en sla op. Zonder eigen URL gebruikt de controle het adres en de sleutel van de assistent. Of zet het
in `server/.env`; dan kan niemand het in de browser uitzetten:

```ini
REVIEW_MODEL=naam-van-het-sterkere-model
# Leeg: dezelfde server en sleutel als AI_URL.
REVIEW_URL=
REVIEW_KEY=
# Hoe vaak afgekeurd mag worden voor de AI moet stoppen: 1 tot 10, standaard 3.
REVIEW_MAX_ATTEMPTS=3
```

**Pogingen.** De monitor telt, niet de AI. In de assistent telt elke afkeuring binnen één vraag. Via MCP en de API
is er geen vraag; daar telt het per soort voorstel, binnen 10 minuten. Is het maximum bereikt, dan wordt er niet
eens meer gecontroleerd en moet de AI stoppen.

**Goed om te weten**

- De controle geldt voor elk voorstel: van de assistent, via MCP, via de API en voor locaties met een agent.
- Is de controle aan en antwoordt het model niet of onleesbaar, dan komt er **geen** voorstel.
- Het model van de controle krijgt de laatste vragen van de gebruiker, de namen, de wijzigingen en het script.
  Wachtwoorden, e-mailadressen en de uitvoer van scripts krijgt het niet. Het heeft geen gereedschap.
- De AI die voorstelt, ziet de regels van de controle niet en kan ze niet wijzigen. Het krijgt wel de reden van een
  afkeuring.
- Een tweede AI kan zich ook vergissen. Ze komt bovenop de vaste regels hieronder en vervangt de beheerder niet.

De regels staan apart in [server/review/](../server/review/): de criteria in `criteria.py`, de instructie in
`instructions.py`.

## Zelf iets aanmaken met het formulier

Voor nieuwe machines hoef je niets te typen aan de AI. Open **Assistent** → **Nieuw**, of klik in een leeg gesprek
op **+ Linux-VM**, **+ Vanaf ISO**, **+ Container** of **+ Kopie**.

```mermaid
flowchart LR
    F[Formulier invullen] --> C[Grenzen en ruimte] --> T[Tweede AI, als ze aanstaat] --> K[Kaart] --> G[Jij keurt goed]
```

Het formulier maakt **alleen een voorstel**. Er gebeurt niets tot een beheerder de kaart goedkeurt.

| Veld | Uitleg |
|---|---|
| Beeld, besturingssysteem of sjabloon | wat in Proxmox klaarstaat. Zet je er een bij, dan staat het in de lijst |
| Aantal en naam | één machine heet precies zoals je typt; meer dan één geeft `naam-01`, `naam-02`, ... |
| CT- of VM-nummer | leeg = Proxmox kiest. Vul je er een in (100 of hoger), dan krijgt de eerste machine dat nummer en tellen de volgende door; een bezet nummer wordt geweigerd |
| Tags | klik aan (`always-on`, `important`, `no-backup`, `ai-no-delete`, `ai-protected`, ...), vul **Mag weg na** (`until-`) of **Van wie** (`owner-`) in, of typ eigen tags zoals `project-x`. Ze staan op de kaart en komen bij de tags van het VLAN of het sjabloon |
| Nesting aan | alleen bij een container, standaard aan. Uitzetten is strenger, maar dan werken nieuwere systemen zoals Debian 13 niet goed en draait Docker niet. Een AI-model kiest dit niet |
| Geheugen, processors, schijf, VLAN | binnen de grenzen. Bij een kopie laat je een veld leeg om dat van het sjabloon te houden |
| Minimumgeheugen | alleen bij VM's (ballooning): wordt het geheugen van de server krap (standaard boven 80%), dan mag Proxmox geheugen van de VM terugnemen tot aan dit minimum. Leeg: de VM houdt alles. Het maakt de VM niet sneller, en de controle of het past rekent met het volle geheugen. Windows heeft hiervoor het VirtIO-stuurprogramma nodig |
| Adres | **Automatisch (DHCP)** of **Vast adres**, zie [hieronder](#een-vast-adres-geven). Niet bij zelf installeren vanaf een ISO: daar vul je het in het installatieprogramma in |
| Pakketten | namen met een spatie ertussen, bv. `nginx git htop`. Bij een vermoedelijke tikfout van een bekend pakket vraagt het formulier of je iets anders bedoelde |
| Toetsenbord | alleen bij een Linux-VM, standaard Belgisch (azerty). Geldt voor de console en de desktop. Het wordt na de pakketten met het script ingesteld, dus je typt de machinenaam om te bevestigen. Bij **Vanaf ISO** kies je het in het installatieprogramma zelf, behalve bij automatisch installeren |
| Eigen script | draait als root, na de pakketten en het toetsenbord |
| Script uit bestand | vult **Eigen script** met een bestand (`.sh`), bijvoorbeeld een script dat een collega je bezorgt. Je kunt het nog lezen en aanpassen; regeleinden van Windows worden omgezet |

Onderaan staat of het past, bijvoorbeeld `Past: 21 van 23 GB schijf`: 3 VM's × 7 GB = 21 GB. De monitor houdt
10% van de server en de opslag vrij, en controleert dit opnieuw bij het voorstel en vóór elke machine.

Heeft een nieuwe VM een script (ook alleen door de toetsenbordkeuze), dan krijgt ze de tijdzone van de
Proxmox-server; een cloud-image staat anders op UTC.

Een installatiescript krijgt 30 minuten; een desktop installeren duurt op harde schijven al snel meer dan tien.

**Toetsenbord, pakketten en scripts** staan alleen in het formulier als `ACTIONS_SCRIPTS=on` staat (voor een VM ook
`ACTIONS_VM_SNIPPET`). De monitor maakt van de pakketnamen zelf de opdracht: `apt-get` voor Debian en Ubuntu,
`apk` voor Alpine, `dnf` voor Fedora, Rocky en Alma, `pacman` voor Arch. Ze staan als script op de kaart, dus je
typt de machinenaam om te bevestigen. Bij **Vanaf ISO** staan pakketten en scripts alleen als je automatisch
installeren aanvinkt.

### Volgorde: eerst de machine, dan het script

Pakketten en scripts zitten niet in de installatie zelf. De monitor maakt eerst de machine en past ze daarna aan.

```mermaid
flowchart LR
    A[Goedkeuren] --> B[CT of VM<br/>aanmaken] --> C[Starten] --> D{Wat voor<br/>machine?}
    D -- container --> F[Script draaien]
    D -- "VM uit cloud-image" --> E[Eerste start<br/>en adres afwachten] --> F
    D -- "VM vanaf ISO" --> G[Besturingssysteem<br/>installeren] --> E
    F --> H[Klaar]
```

In die volgorde staan op de machine: eerst je pakketten, dan het toetsenbord (alleen Linux-VM), dan je eigen script.

- Een script vraagt **Meteen starten**: op een machine die uit staat kan niets draaien.
- **Mislukt het script, dan blijft de machine bestaan**, deels ingericht. De uitvoer staat op de kaart. Pas het
  script aan en verwijder de machine voor je opnieuw probeert. Bij meerdere machines begint er geen nieuwe.
- Een kopie van een sjabloon en een ISO die je met de hand doorloopt, krijgen geen script.

### Een vast adres geven

Kies bij **Adres** voor **Vast adres** en vul in:

| Veld | Voorbeeld | Uitleg |
|---|---|---|
| IP-adres (bij meerdere: eerste adres) | `192.168.0.50/24` | met de grootte van het netwerk erachter. `/24` = adressen van `.1` tot `.254` |
| Gateway | `192.168.0.1` | het adres van de router, in hetzelfde netwerk |
| DNS-server | leeg | leeg = dezelfde als de Proxmox-server |

Bij meerdere machines telt de monitor door: 3 machines vanaf `.50` krijgen `.50`, `.51` en `.52`.

> **Kies adressen buiten het DHCP-bereik van je router.** Deelt de router `.100` tot `.200` uit, neem dan bijvoorbeeld
> `.50`. Anders kan de router hetzelfde adres later aan een ander toestel geven. De monitor kan dat bereik niet zien.

```mermaid
flowchart LR
    A[".1<br/>router"] --- B[".2 tot .99<br/>vrij voor vaste adressen"] --- C[".100 tot .200<br/>DHCP van de router"]
```

De monitor weigert een adres dat de Proxmox-server zelf heeft, of dat vast staat ingesteld bij een machine die het
token van de monitor mag bekijken. Andere toestellen en machines met DHCP ziet hij niet.

Dit werkt voor:

| Machine | Zo komt het adres erop |
|---|---|
| Container | in de netwerkkaart, door Proxmox |
| Linux-VM uit een cloud-image | via cloud-init bij de eerste start |
| Kopie van een sjabloon | een container altijd; een VM alleen als het sjabloon een cloud-init-schijf heeft |
| Automatisch installeren | het geïnstalleerde systeem krijgt het adres. **Tijdens** het installeren is nog DHCP nodig |

Bij automatisch installeren zonder DNS-server neemt de monitor die van de Proxmox-server.

Een workflow geeft hetzelfde mee als `fixedAddress` in de [voorstel-API](n8n.md). Aan de assistent of via MCP kun je
het adres en de gateway erbij zeggen; een AI-model kiest zelf nooit een adres. Het adres van een **bestaande**
machine wijzigen kan niet.
Werkt de monitor met een agent op een andere locatie, werk die agent dan ook bij; anders staat er *adres via DHCP*
op de kaart.

### Oefeningen met bewuste fouten (voor opleidingen)

Een oefening waarin cursisten fouten moeten zoeken, bevat die fouten met opzet. De controle-AI zou ze afkeuren.

1. Zet eenmalig `ACTIONS_EXERCISES=on` in `server/.env` (samen met `ACTIONS_SCRIPTS=on`) en herstart de monitor.
   Dit staat standaard uit, en zonder deze regel is er in het formulier niets van te zien.
2. Vul het formulier in met een eigen script en vink **Oefening met bewuste fouten** aan.
3. Lees het script op de kaart en keur goed. Op de kaart staat dat het een oefening is.

| De controle-AI laat toe (binnen de nieuwe machine) | Blijft afgekeurd |
|---|---|
| verkeerde instellingen, te ruime rechten | wat het netwerk, andere machines of Proxmox raakt |
| kapotte of uitgeschakelde diensten | een achterdeur, sleutel of account voor een buitenstaander |
| zwakke configuratie | gegevens wegsturen, logboeken wissen, onbekende downloads |

Alleen dit vinkje in het formulier doet dat: een vraag aan de assistent of een ander programma kan het niet
aanzetten. De controle-AI blijft een model dat zich kan vergissen; een mens leest en beslist. Zet zulke machines
liefst op een apart VLAN zonder toegang tot de rest van het netwerk.

### Zelf installeren vanaf een ISO

Voor wie het installeren zelf wil doen of laten doen, met alle stappen van het installatieprogramma.

1. Zet in Proxmox een ISO klaar: **local** → **ISO Images** → **Download from URL** of **Upload**. Voor Debian is
   de "netinst"-ISO van debian.org genoeg.
2. Kies in het formulier **Vanaf ISO**, de ISO, het aantal en een naam. Vink **Automatisch installeren** uit (bij een
   ISO die de monitor kent staat het aan) en keur de kaart goed.
3. Elke VM start met een lege schijf vanaf de ISO. Op de kaart staat per VM een knop **Console van ... openen**.
4. Loop in de console het installatieprogramma door. Gebruikersnaam en wachtwoord kies je daar, per VM.

De console is die van Proxmox zelf: je moet daar aangemeld zijn met een account dat de console van de VM mag openen,
en het adres van Proxmox moet vanaf je toestel bereikbaar zijn (thuis, of via een VPN).

Dit is gemaakt voor Linux. Windows vraagt andere virtuele hardware (virtio-stuurprogramma's, en voor Windows 11 ook
EFI en TPM) en werkt zo niet zonder meer.

### Automatisch installeren

Dezelfde installatie van nul, maar zonder te klikken, voor meerdere VM's, na elkaar of een paar tegelijk. Bij een
ISO die de monitor kent, staat dit **standaard aan**.

#### Zo werkt het: opstarten van de ISO, niet via PXE

De monitor gebruikt **geen PXE-boot**. Je hoeft niets aan je DHCP-server te veranderen en er is geen TFTP-server.

1. De VM start **van de ISO** in Proxmox, zoals bij een installatie met de hand.
2. In het opstartmenu **typt de monitor** een paar regels, via de toetsaanslagen van Proxmox (`sendkey`). Daarin
   staat het adres van het antwoordbestand.
3. De installer **haalt dat bestand over http** bij de monitor (poort 8099): naam, gebruiker, netwerk, toetsenbord.
4. Hij installeert zichzelf en herstart. De guest agent meldt daarna het adres.

| | Zoals de monitor het doet | PXE-boot |
|---|---|---|
| Waar start de VM van | de ISO in Proxmox | het netwerk |
| Wat moet er in je netwerk | niets extra, gewoon DHCP | DHCP-instellingen en een TFTP-server |
| Hoe weet de installer wat hij moet doen | ingetypt in het opstartmenu | in het bestand van de PXE-server |

```mermaid
sequenceDiagram
    participant B as Beheerder
    participant M as Monitor
    participant P as Proxmox
    participant V as Nieuwe VM
    B->>M: kaart goedkeuren, account kiezen
    M->>P: VM maken met de ISO en starten
    M->>P: opstartregels als toetsaanslagen
    P->>V: installer starten
    V->>M: eigen antwoorden ophalen (poort 8099)
    V->>V: installeren en herstarten
    M->>P: wachten tot de guest agent het adres meldt
    M-->>B: geïnstalleerd, met adres
```

**Eenmalig klaarzetten**

1. Een ISO onder **local → ISO Images** (of je eigen ISO-opslag), een van de soorten hieronder. Voor andere ISO's, of een nieuwere versie die iets
   anders vraagt, maak je [een eigen installer](installers.md).

   | Systeem | Bestandsnaam bevat | Antwoorden | Pakketten tijdens de installatie |
   |---|---|---|---|
   | Ubuntu Server | `ubuntu` en `live-server` | autoinstall | van de ISO, plus de guest agent van het internet |
   | Debian | `debian` en `netinst` | preseed | van `deb.debian.org`: de VM moet op het internet kunnen |
   | Fedora Server | `fedora`, `server` en `netinst` of `dvd` | kickstart | netinst: van het internet; dvd: van de ISO. De guest agent van het internet |
   | Rocky Linux, AlmaLinux | `rocky` of `almalinux`, met de versie, en `minimal` of `dvd` | kickstart | van de ISO, plus de guest agent van het internet |

2. De rechten voor de rol, in de shell van de node:

```sh
pveum role modify AiMachines --append 1 --privs "VM.Config.CDROM VM.Config.HWType VM.GuestAgent.Audit VM.Console"
```

3. In `server/.env`: `INSTALL_URL=http://<adres-van-de-monitor>:8099`.
4. In `.env`: `:docker-compose.install.yml` achteraan `COMPOSE_FILE`, en daarna `docker compose up -d`.

**Gebruiken:** **Vanaf ISO** → kies de ISO (**Automatisch installeren** staat aan) → kies het toetsenbord →
**Voorstel maken**. Blijf in de console van het toetsenbord af terwijl de monitor typt. Op
de kaart kies je het account: zelf een naam en wachtwoord, of **een account per machine** met een lijst om te
downloaden. Die gebruiker mag `sudo`; `root` krijgt geen wachtwoord.

Elke VM krijgt Engels als taal, het gekozen toetsenbord, de tijdzone van de Proxmox-server, de hele schijf,
OpenSSH en de guest agent. Ze installeren op de eerste schijf (`/dev/sda`), zonder grafisch bureaublad.
**Rocky en AlmaLinux 10** vragen een processor van het niveau x86-64-v3; de monitor zet de VM dan op dat type, en op
een oudere server start ze niet. Neem daar versie 9. Reken op ongeveer een kwartier per VM, op harde schijven langer. Dat is een
**schatting**. Na een geslaagde installatie onthoudt de monitor hoe lang die duurde, en de kaart schat de volgende
keer op basis van de laatste vijf met dezelfde installer en opslag. Hoeveel VM's naast elkaar
installeren, stel je in bij de [grenzen](#grenzen-en-controle-op-ruimte). De monitor wordt in die tijd beter niet
herstart.

**Verwijder of stop je een VM tijdens het installeren**, dan merkt de monitor dat na ongeveer een halve minuut. De
kaart zegt wat er gebeurde en de volgende machines van dat voorstel worden niet meer gemaakt. Ook een Linux-VM uit
een cloud-image met een script wordt zo bewaakt.

**Pakketten en een script erbij** (met `ACTIONS_SCRIPTS=on`): zo bouw je een oefenomgeving vanaf nul. De installer
zet dan een tijdelijke sleutel van de monitor bij `root`. Na de herstart logt de monitor daarmee in via SSH,
voert het script als root uit en haalt de sleutel weer weg. De monitor moet de VM dus via SSH (poort 22) kunnen
bereiken. Mislukt het script, dan is het systeem wel geïnstalleerd en staat de uitvoer op de kaart.

**Wat er open staat:** poort 8099 geeft alleen de antwoorden van de installatie die nu loopt, onder een geheim
adres, over gewoon http. Daarin staan de gebruikersnaam en een versleutelde vorm (hash) van het wachtwoord, niet
het wachtwoord zelf. Gebruik dit dus alleen binnen een eigen netwerk en zet de poort nooit open naar het internet.

### Voorinstellingen

Een voorinstelling is een ingevuld formulier met een naam, bijvoorbeeld *Webserver voor de les*.

- **Bewaren:** vul het formulier in, klik onderaan op **Deze instellingen bewaren**, typ een naam en klik **Bewaar**. Dezelfde naam vervangt
  de oude.
- **Gebruiken:** kies het in de lijst, pas aan wat nodig is en klik **Voorstel maken**.
- **Verwijderen:** kies het en klik **Verwijder voorinstelling**.

Voorinstellingen staan op de server, dus elke beheerder ziet dezelfde. Er staat nooit een wachtwoord in. Zet ook geen
wachtwoord in een eigen script, want dat wordt mee bewaard.

## Wat vaststaat

- Een AI kan alleen voorstellen. Een gereedschap om goed te keuren of uit te voeren bestaat niet, welk merk of
  model er ook gekoppeld is.
- Goedkeuren kan alleen een ingelogde beheerder, met de knop. Zonder login staat de functie uit.
- Uitgevoerd wordt precies wat in het voorstel staat, één keer, binnen 10 minuten.
- Nieuwe containers zijn altijd **unprivileged**, zonder koppelingen met de server. `nesting` staat aan, zoals
  Proxmox zelf standaard doet; nieuwere systemen zoals Debian 13 hebben dat nodig. Alleen in het formulier kan een
  beheerder het uitvinken.
- De gebruikersnaam en het wachtwoord typt de beheerder bij het goedkeuren. De AI ziet ze niet en de monitor
  bewaart het wachtwoord niet.
- Een schijf van een bestaande machine wordt alleen **groter**, nooit kleiner of verwijderd. Bij een VM moet de
  partitie daarna in de VM zelf nog vergroot worden.
- Bij een grotere schijf, terugzetten naar een momentopname en een script in een bestaande container typt de
  beheerder eerst de naam van de machine. **Na terugzetten is alles van na die momentopname weg.**
- **Verwijderen** kan alleen bij containers en VM's die de monitor zelf heeft aangemaakt en die uit staan. Jij typt bij
  één container zijn naam, bij meer `verwijder` met het aantal (bijvoorbeeld `verwijder 12`). Dit kan niet
  ongedaan gemaakt worden; back-ups blijven bestaan. De monitor herkent zijn eigen machines aan de netwerkkaart,
  zodat een andere machine die later hetzelfde nummer krijgt blijft staan.
- Bij **hard uitzetten**, bij het uitzetten van een machine met de tag `always-on`, en bij het weghalen van die
  tag, typt de beheerder eerst de naam van de machine.
- Een machine met de tag `ai-protected` blijft altijd buiten bereik. Bij tags maken hoofdletters niet uit.
- Een machine met de tag `ai-no-delete` kan niet verwijderd worden via de monitor. Aan/uit, back-up en de rest
  blijven werken. In Proxmox zelf kun je ze wel verwijderen; wil je dat ook tegenhouden, zet dan bij de machine
  **Options → Protection** aan.
- Tags die met `ai-` beginnen, kan een AI **geven** (op de kaart, die jij goedkeurt), maar nooit **weghalen**.
  Andere tags haalt ze weg als je erom vraagt.
- Een VLAN wijzigen kan alleen naar de [toegelaten VLAN's](#vlans-laten-wijzigen-mag-hoeft-niet), nooit bij de tag
  `ai-no-vlan`, en de beheerder typt eerst de naam van de machine.
- Is er tussen voorstel en goedkeuring iets veranderd aan de machine, dan wordt er niets uitgevoerd.
- De voorstellen blijven bewaard, met wie ze goedkeurde. Wordt de monitor herstart terwijl er een wordt uitgevoerd,
  dan staat dat daarna op mislukt: kijk in Proxmox wat er al gebeurd is.

Een AI die zelf een token of wachtwoord van Proxmox heeft, of via SSH op een server werkt, gaat buiten de
monitor om. Geef een AI dat niet.

## Gebruiker en wachtwoord van een nieuwe container

| Gebruikersnaam | Wat er gebeurt |
|---|---|
| Leeg (of `root`) | `root` krijgt het wachtwoord |
| Bijvoorbeeld `jan` | `jan` wordt een gewone gebruiker met dat wachtwoord. `root` krijgt alleen een wachtwoord als je er apart een invult |

Laat je dat veld leeg, dan gaat beheren als `root` in de shell van de Proxmox-server, met `pct enter <nummer>`.
Een eigen wachtwoord voor `root` werkt in de console, niet via SSH (zo staat Debian standaard ingesteld).

Proxmox kan zelf geen gebruiker aanmaken. De monitor logt daarom één keer via SSH in op de nieuwe container,
met een sleutel die alleen voor die machine bestaat, maakt de gebruiker aan en verwijdert de sleutel. Daarvoor:

- moet de container starten en moet de monitor hem over het netwerk kunnen bereiken (let op bij VLAN's);
- moet het besturingssysteem een SSH-server hebben, zoals de Debian-templates;
- kan de monitor bij die eerste keer niet controleren of het echt de nieuwe container is die antwoordt.
  Gebruik dit niet op een netwerk waar onbekenden kunnen meeluisteren.

Lukt het niet, dan staat er in het voorstel dat de container wel bestaat maar de gebruiker niet.

### Een account per machine, bijvoorbeeld per gebruiker

Maak je meer dan één container of VM in één voorstel, dan kies je op de kaart tussen **Eén account voor alle
machines** en **Een account per machine**.

Bij een account per machine plak je de namen, één per regel en evenveel als er machines zijn. `Zoë Van den Berg`
wordt de gebruiker `zoe-van-den-berg`. Laat je het veld leeg, dan zijn het `gebruiker01`, `gebruiker02`, ...

De monitor maakt voor elke gebruiker een wachtwoord van 12 tekens en toont na het goedkeuren **één keer** een
lijst met machine, IP-adres, gebruiker en wachtwoord. **Download die meteen:** de wachtwoorden worden nergens
bewaard, en na het herladen van de pagina zijn ze weg. Geen van beide AI's krijgt de namen of wachtwoorden.

- Het IP-adres verschijnt in de lijst zodra de machine klaar is. Voor een VM is daarvoor de guest agent nodig
  (`ACTIONS_VM_SNIPPET`).
- Bij containers beheer je `root` dan via `pct enter <nummer>` op de server.
- Dit kan niet bij kopieën van een sjabloon.

## De AI laten installeren (experimenteel)

Voor een ISO zonder antwoordbestand, zoals Ubuntu Desktop, kan een AI de installatie doen: ze kijkt naar het scherm
van de nieuwe VM en bedient muis en toetsenbord.

1. Zet in `server/.env` `ACTIONS_SCREEN_MODEL` op een **model met vision**, een model dat beelden kan lezen. Het
   draait op de AI-server van de assistent. Voor elke installatie toont de monitor het model een proefbeeld; wijst het
   de verkeerde plaats aan, dan wordt er niets gemaakt.
2. Kies bij **Nieuw → Vanaf ISO** de ISO en vink **De AI installeert** aan. Dat vinkje staat er alleen bij een ISO
   zonder automatische installatie.
3. Kies of je een **grafisch bureaublad** en een **SSH-server** wilt, en geef eventueel **extra aanwijzingen**.
   Een aanwijzing geldt alleen tijdens het installeren.
4. Keur goed en typ de gebruikersnaam en het wachtwoord. Kijk mee in de console van Proxmox, zonder te typen.

| Goed om te weten | |
|---|---|
| Pakketten en script | dezelfde velden als bij de andere manieren, zie hieronder |
| Duur | al snel 20 tot 60 minuten; na 90 minuten of 250 stappen stopt de AI |
| Wachtwoord | de monitor typt het zelf, de AI krijgt de tekst niet. Klikt de AI in een verkeerd veld of op "wachtwoord tonen", dan staat het wel leesbaar op een schermbeeld. Kies daarom een tijdelijk wachtwoord en verander het na de installatie |
| Privacy | de schermbeelden van die ene VM gaan naar je AI-server |
| Stoppen | zet de VM uit in Proxmox; de AI houdt dan op |
| Mislukt | de VM blijft staan: neem het over in de console of verwijder haar |
| Niet mogelijk | meer dan 1 VM per voorstel, een vast adres, locaties met een agent |

#### Pakketten, een eigen script en SSH

Dit vraagt `ACTIONS_SCRIPTS=on` en `INSTALL_URL` (dezelfde als bij automatisch installeren). Na het herstarten
meldt de AI zich aan en opent een terminal. Daar typt de monitor **één regel** die het script ophaalt en met `sudo`
uitvoert; de AI noemt alleen de plaats en kent de regel niet. Voor die regel, en voor het wachtwoord van
`sudo`, kijkt de monitor met een aparte vraag of er echt een terminal voor staat: anders typt hij niets, zodat
de regel niet in een browser of zoekveld belandt. Het blijft het oordeel van een AI, geen garantie.

- Het script staat op de kaart, de reviewer controleert het en je typt de naam ter bevestiging.
- De VM meldt zelf of het **gelukt of mislukt** is. De uitvoer blijft in de VM, in `/var/log/monitor-script.log`.
- Een **SSH-server** vink je bij Debian aan in het installatieprogramma. Bij andere systemen zet de monitor ze in
  het script.
- De VM moet `INSTALL_URL` en de pakketbronnen kunnen bereiken.

**Geprobeerd** (nog als proefscript, telkens één keer, zonder SSH-server of script): Debian en Ubuntu Desktop. Windows en andere systemen zijn
niet geprobeerd.

Eigen opdrachten per systeem zet je als `.toml` in `installers/screen/` (in Docker gemount door
`docker-compose.install.yml`):

```toml
label = "Linux Mint"
match = ["linuxmint"]          # woorden die in de bestandsnaam van de ISO staan
always_desktop = true          # kent alleen een versie met bureaublad
instructions = """
Install Linux Mint. Erase the disk. You are done at the login screen.
"""
```

## Een machine meteen laten inrichten (scripts)

Staan scripts aan, dan kan de AI bij **nieuwe containers en VM's uit een cloud-image** een script voorstellen dat na
het aanmaken als `root` draait (in het formulier ook na een automatische installatie): software installeren, instellingen zetten, of een opgave met een fout erin klaarzetten.

- Zet het aan met `ACTIONS_SCRIPTS=on` in `server/.env`. Standaard staat het uit.
- Het **hele script** staat op de kaart. Wat daar staat, is exact wat draait. **Lees het**: de uitleg van de AI
  kan afwijken van wat het script doet.
- Je typt de naam van de eerste machine om te bevestigen.
- Bij meer machines gaat het één voor één, of met zoveel tegelijk als bij de
  [grenzen](#grenzen-en-controle-op-ruimte) staat. Stopt een script met een fout, dan begint er geen nieuwe machine.
- Wat het script toont, zie alleen jij. De AI krijgt het niet, want er kunnen wachtwoorden in staan.
- Het script en de uitvoer (de laatste 4000 tekens) blijven bewaard bij het voorstel.

Een script kan alles binnen die machine, ook het netwerk op waar ze in zit. Zet proefmachines
liefst op een eigen VLAN.

## Een script in een bestaande container

Met `ACTIONS_SCRIPTS=on` kan een AI ook een script voorstellen voor een container die al bestaat. Dat kan alleen
in een container die jij zelf openzet. Begin met een container waar niets belangrijks op staat.

1. In de monitor: **Instellingen → Verbindingen → Scripts in bestaande containers**. Kies de container en kopieer
   de regel met de publieke sleutel van de monitor.
2. Plak die in de shell van de Proxmox-server die erbij staat. In de container moet een SSH-server draaien, zoals in
   de Debian-templates.
3. Geef de container in Proxmox de tag `ai-scripts`. Een AI kan die tag alleen voorstellen (jij keurt goed) en nooit weghalen.
4. Geef het token rechten op de container, zie [Bestaande machines laten beheren](#bestaande-machines-laten-beheren-mag-hoeft-niet).

Daarna kun je vragen: "installeer nginx op test-01". Het hele script staat op de kaart, je typt de naam van de
container en de uitvoer zie alleen jij.

- De container moet draaien en de monitor moet hem over het netwerk kunnen bereiken.
- Bij de eerste keer onthoudt de monitor de SSH-sleutel van de container. Antwoordt er later een andere, dan
  wordt er niets uitgevoerd. Die eerste keer kan hij niet controleren of het de juiste machine is.
- Weer dichtzetten: haal de tag `ai-scripts` weg, en haal de sleutel uit `/root/.ssh/authorized_keys`.

## Meldregels en grenzen

Vraag bijvoorbeeld "mail me als gezinsbord uitvalt" of "meld opslag pas vanaf 95%". De AI stelt een
meldregel of nieuwe grenzen voor; er verandert pas iets na goedkeuring. Een regel met dezelfde
naam als een bestaande wijzigt die.

De AI ziet en kiest **geen e-mailadressen**. Een gewijzigde regel houdt zijn ontvangers en zijn pushmeldingen; push
aanzetten doe je zelf. Een nieuwe regel gaat
naar iedereen die al bij een andere regel staat; de kaart toont hoeveel adressen dat zijn. Staat er nog nergens
een adres, dan vul je het zelf in onder **Instellingen**. Verwijderen kan een AI niet.

## 1. In Proxmox

Alles in één keer kan met een script: [proxmox-rechten.md](proxmox-rechten.md). Hieronder dezelfde stappen met de
hand.

In de shell van een node. Vervang `local-lvm` door de opslag voor de nieuwe machines, `local` door de opslag
met de besturingssystemen en `vmbr0` door de netwerkbrug.

```sh
pveum pool add ai
pveum role add AiMachines --privs "VM.Allocate VM.Clone VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory VM.Config.Disk VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup Pool.Audit"
pveum user add ai-actions@pve
pveum acl modify /pool/ai --users ai-actions@pve --roles AiMachines
pveum acl modify /storage/local-lvm --users ai-actions@pve --roles PVEDatastoreUser
pveum acl modify /storage/local --users ai-actions@pve --roles PVEDatastoreUser
pveum acl modify /sdn/zones/localnetwork --users ai-actions@pve --roles PVESDNUser
pveum acl modify /nodes --users ai-actions@pve --roles PVEAuditor
pveum user token add ai-actions@pve monitor --privsep 0
```

De laatste opdracht toont het geheim van het token **één keer**.

Dit token kan alleen in de pool `ai` machines aanmaken. Het token waarmee de monitor uitleest
blijft alleen-lezen. De laatste regel met `/nodes` is alleen lezen: daarmee staat bij een voorstel een
waarschuwing als de server te weinig geheugen vrij heeft.

Voor nieuwe containers is een besturingssysteem nodig op die opslag. In de webinterface van Proxmox:
de opslag `local` → **CT Templates** → **Templates**.

### Bestaande machines laten beheren (mag, hoeft niet)

Wat in de pool `ai` staat, kan de AI al voorstellen te beheren. Voor een andere machine kies je dat per stuk.
Maak eerst één keer de rol, zonder recht om te verwijderen:

```sh
pveum role add AiOperate --privs "VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory VM.Config.Disk VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup"
```

`VM.Config.Options` is voor tags, `VM.Snapshot` voor momentopnames en terugzetten, `VM.Backup` voor back-ups,
`VM.Config.Disk` voor een grotere schijf, `VM.Config.Network` voor het VLAN en `VM.PowerMgmt` ook voor scripts. Laat weg wat de AI niet mag
voorstellen.

Een grotere schijf vraagt ook recht op de opslag waar die schijf staat (voor `local-lvm` gaf je dat hierboven al):

```sh
pveum acl modify /storage/mpool-vm --users ai-actions@pve --roles PVEDatastoreUser
```

Daarna per machine, met het nummer ervan:

```sh
pveum acl modify /vms/103 --users ai-actions@pve --roles AiOperate
```

Weer intrekken:

```sh
pveum acl delete /vms/103 --users ai-actions@pve --roles AiOperate
```

### Back-ups laten starten (mag, hoeft niet)

Kies de opslag voor de back-ups, bijvoorbeeld `nas-backup`, geef het token daar recht op en zet hem in
`server/.env` als `ACTIONS_BACKUP_STORAGE`:

```sh
pveum acl modify /storage/nas-backup --users ai-actions@pve --roles PVEDatastoreUser
```

### VLAN's laten wijzigen (mag, hoeft niet)

Vul onder **Instellingen → AI** in welke VLAN's de AI mag kiezen, met `0` voor "geen VLAN", bijvoorbeeld `0, 10`.
Dat werkt meteen. Wil je de lijst vastzetten, zet haar dan in `server/.env`; de app toont haar dan alleen nog:

```
ACTIONS_VLANS=0,10
```

Een nieuwe container kan alleen in een VLAN uit deze lijst, of in geen VLAN. Is de lijst leeg, dan kan de AI geen
enkel VLAN wijzigen en komt een nieuwe container in geen VLAN. Geef een machine de tag `ai-no-vlan` om haar netwerk met rust te laten; de AI kan die tag nooit
weghalen.

- De monitor zet in Proxmox ook de tag `vlan10` (met het nummer) op de machine, en past die aan bij een wijziging,
  zodat het VLAN daar zichtbaar is. Nieuwe machines in een VLAN krijgen de tag meteen. Daarvoor is `VM.Config.Options`
  nodig. Machines die al in een VLAN stonden, krijgen de tag pas bij een wijziging.
- Bij het goedkeuren typ je de naam van de machine, want ze kan hierdoor onbereikbaar worden. Denk ook aan de
  monitor zelf en de proxy.
- De brug moet in Proxmox op **VLAN aware** staan en de switch moet het VLAN doorlaten. De monitor past de brug en
  de switch niet aan.
- Een vast IP-adres in de machine verandert niet mee.
- Een netwerkkaart met een trunk wordt niet aangeraakt.
- De kaart toont het nieuwe VLAN binnen een minuut.
- Bij een nieuwe container in een VLAN komt het adres via DHCP. Deelt niemand in dat VLAN adressen uit, dan lukt het
  inrichten (gebruiker of script) niet. Het voorstel waarschuwt daarvoor, en ook als de brug niet op **VLAN aware** staat.

De rol moet `VM.Config.Network` hebben (zie hierboven) en het token `PVESDNUser` op `/sdn/zones/localnetwork`,
zoals in de eerste opdrachten.

### Een bestaande installatie bijwerken

Zijn de rollen al eerder gemaakt, dan krijgen ze de nieuwe rechten zo (de tweede regel alleen als `AiOperate`
bestaat):

```sh
pveum role modify AiMachines --privs "VM.Snapshot VM.Backup" --append
pveum role modify AiOperate --privs "VM.Config.Disk VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup" --append
```

### Nieuwe VM's uit een cloud-image (mag, hoeft niet)

Een **cloud-image** is een schijf waarop Linux al geïnstalleerd is. Bij de eerste start stelt **cloud-init** de
naam, de gebruiker, het wachtwoord en het netwerk in. Er valt niets te installeren of aan te klikken. Proxmox 8.4
of nieuwer is nodig.

1. **Datacenter → Storage → local → Edit:** bij Content ook **Import** en **Snippets** aanvinken.
2. In de shell van de node: het beeld ophalen, het bestandje voor de guest agent maken en de rechten toevoegen.

```sh
mkdir -p /var/lib/vz/import /var/lib/vz/snippets
wget -O /var/lib/vz/import/debian-13-generic-amd64.qcow2 \
  https://cloud.debian.org/images/cloud/trixie/latest/debian-13-generic-amd64.qcow2
cat > /var/lib/vz/snippets/monitor-agent.yaml <<'EOF'
#cloud-config
# Alleen nodig om ook via SSH met een wachtwoord in te loggen.
ssh_pwauth: true
# Toetsenbord van de console: be is Belgisch azerty, us qwerty.
keyboard:
  layout: be
packages:
  - qemu-guest-agent
  - keyboard-configuration
  - console-setup
runcmd:
  - systemctl start qemu-guest-agent
  - setupcon -k --force
EOF
pveum role modify AiMachines --append 1 --privs "VM.Config.Cloudinit VM.Config.CDROM VM.Config.HWType VM.GuestAgent.Audit"
```

In Proxmox 8 heet het laatste recht `VM.Monitor`.

Zonder de regels `keyboard` staat de console van een cloud-image op **qwerty**, en komen met een azerty-toetsenbord
andere letters aan, ook in het wachtwoord. Het bestandje geldt alleen voor VM's die je daarna aanmaakt.

3. In `server/.env`, en daarna de monitor herstarten:

```ini
ACTIONS_VM_SNIPPET=local:snippets/monitor-agent.yaml
# Alleen als de beelden niet op de opslag local staan.
ACTIONS_IMAGE_STORAGE=
```

Zonder `ACTIONS_VM_SNIPPET` worden VM's wel aangemaakt, maar zonder guest agent: er kan dan geen script in draaien.
Het bestandje installeert de agent van het internet, dus de VM moet bij de eerste start naar buiten kunnen.

Vraag daarna bijvoorbeeld: "Maak 2 Debian-VM's met nginx, namen web." Bij het goedkeuren kies je een
**gebruikersnaam** (niet root, die kan op een cloud-image niet inloggen) en een wachtwoord. Die gebruiker mag
`sudo` zonder wachtwoord. Een script draait als root via die gebruiker, met een sleutel die alleen voor die VM
gemaakt wordt en daarna weer verwijderd is. Inloggen kan in Proxmox via **Console**.

## 2. Een eigen sjabloon (mag, hoeft niet)

Maak een VM of container zoals de kopieën moeten beginnen, zet hem in de pool `ai`, geef hem de tag
`ai-template` en kies **Convert to template**.

Alle kopieën hebben **dezelfde wachtwoorden** als het sjabloon.

Proxmox maakt geen sjabloon van een machine met momentopnames: verwijder die eerst onder **Snapshots**.

## 3. In de monitor

In `server/.env`, daarna de monitor opnieuw starten:

```
ACTIONS_TOKEN_ID=ai-actions@pve!monitor
ACTIONS_TOKEN_SECRET=het-geheim
ACTIONS_POOL=ai
ACTIONS_STORAGE=local-lvm
ACTIONS_TEMPLATE_STORAGE=local
ACTIONS_BRIDGE=vmbr0
ACTIONS_BACKUP_STORAGE=
ACTIONS_VLANS=
# Alleen voor automatisch installeren.
INSTALL_URL=
```

Het adres en het certificaat komen van `PROXMOX_URL` en `PROXMOX_CA_FILE`. Staan die er niet, vul dan
`ACTIONS_PROXMOX_URL` (en zo nodig `ACTIONS_CA_FILE`) in. De login moet aan staan; voor MCP ook `READ_KEY`.

## Gebruiken

1. Vraag de AI wat er beschikbaar is, en daarna wat er moet gebeuren.
2. Open in de webpagina **Assistent**: een wachtend voorstel staat als kaart in het gesprek. Controleer elke regel.
   Wat voorbij is, vind je onder **Geschiedenis**. Zonder eigen AI-model heet de
   knop **Voorstellen**.
3. Staat de [controle](#controle-door-een-tweede-ai-mag-hoeft-niet) aan, lees dan ook haar oordeel op de kaart.
4. Kies bij nieuwe containers een wachtwoord van minstens 8 tekens, en als je wilt een gebruikersnaam. Bij nieuwe VM's
   is een gebruikersnaam verplicht.
5. Klik op **Goedkeuren en uitvoeren** of **Afwijzen**. Per machine staat erbij of het gelukt is, met de
   waarschuwingen van Proxmox. Na een fout stopt de reeks; de kaart noemt welke machines niet meer zijn uitgevoerd.
   Grote reeksen lopen op de achtergrond: nieuwe machines worden één voor één gemaakt, of een paar
   [tegelijk](#grenzen-en-controle-op-ruimte). Zolang het loopt toont de kaart een groene voortgangsbalk, waar elke
   machine die bezig is staat (bij één tegelijk met alle stappen: afgevinkt, bezig of nog te doen), welke machines
   nog wachten en **hoelang het al bezig is**. Het venster mag dicht.

## Nog niet mogelijk

- Een script draaien in een bestaande VM, of in een kopie van een sjabloon.
- Een ISO vanzelf laten installeren waarvoor geen installer is (zelf toevoegen kan: [installers.md](installers.md)),
  en een VM vanaf een ISO door een AI laten voorstellen. Zie de [studie](studie-vm-installatie.md).
- Een schijf verkleinen of toevoegen.
- Aan het netwerk van een bestaande machine iets anders aanpassen dan het VLAN, zoals de brug of het IP-adres.
- Een momentopname verwijderen, en een back-up terugzetten.
- Meldregels verwijderen, en de mailserver, ontvangers of verbindingen instellen.
- Machines verwijderen die niet door de monitor zijn aangemaakt: dat gebeurt met de hand in Proxmox.
- Op een locatie met een agent: meldregels en grenzen, en voorstellen via `/mcp` of de HTTP-API. Wat daar wel kan,
  zie [agent.md](agent.md#voorstellen-uitvoeren-op-de-locatie-optioneel).
