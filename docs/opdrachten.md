# AI-opdrachten met goedkeuring

Een AI zet een wijziging in Proxmox klaar als **voorstel**, vanuit de assistent van de webpagina
([assistent.md](assistent.md)) of via MCP ([mcp.md](mcp.md)). Er gebeurt pas iets als een beheerder in de webpagina
op **Goedkeuren en uitvoeren** klikt. Zonder AI kan het ook: nieuwe machines vul je in een
[formulier](machines.md) in, met dezelfde goedkeuring.

Voorbeelden van vragen: "Maak 3 containers met Debian 13, 2 GB geheugen en 16 GB schijf, namen web", "Geef web
2 GB geheugen", "Zet test-01 op VLAN 10", "Verwijder test-01 en test-02".

> **Op een echte Proxmox beproefd:** containers en VM's maken (ook meerdere tegelijk), automatisch installeren,
> een AI die Ubuntu Desktop installeert (één keer), scripts, een momentopname maken en terugzetten, een schijf
> vergroten, een sjabloon kopiëren, verwijderen en een locatie met een agent.

| Onderwerp | Waar |
|---|---|
| Aanzetten | [Instellen](#instellen) · [rechten in Proxmox](proxmox-rechten.md) |
| Een voorstel behandelen | [Gebruiken](#gebruiken) |
| Wat kan en wat niet | [Wat de AI kan voorstellen](#wat-de-ai-kan-voorstellen) · [Nog niet mogelijk](#nog-niet-mogelijk) |
| Veiligheid | [Wat vaststaat](#wat-vaststaat) · [Grenzen](#grenzen-en-controle-op-ruimte) · [Tweede AI](#controle-door-een-tweede-ai-mag-hoeft-niet) |
| Nieuwe machines maken | [machines.md](machines.md) |

## Instellen

AI-opdrachten staan standaard uit en werken alleen **met login**.

1. **Proxmox:** maak de pool `ai`, de rol en een tweede token. Dat kan met [één commando of met de
   hand](proxmox-rechten.md). Dit token werkt alleen in de pool; het token waarmee de monitor uitleest blijft
   alleen-lezen.
2. **Certificaat:** zet `pve-root-ca.pem` van die Proxmox in `server/certs/`.
3. **Monitor:** vul `server/.env` in en voer `docker compose up -d` uit.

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

## Wat de AI kan voorstellen

| Voorstel | Wat de AI mag kiezen |
|---|---|
| Nieuwe containers | besturingssysteem, aantal, naam, geheugen, processors, schijf, VLAN, starten |
| [Nieuwe Linux-VM's](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet) | beeld, aantal, naam, geheugen, processors, schijf, VLAN, starten, script |
| [Lege VM's om zelf te installeren](machines.md#zelf-installeren-vanaf-een-iso) (alleen via het formulier) | ISO, aantal, naam, geheugen, processors, schijf, VLAN, starten |
| [Linux dat zichzelf installeert](machines.md#automatisch-installeren) (alleen via het formulier) | ISO, aantal, naam, geheugen, processors, schijf, VLAN, toetsenbord |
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

| Controle | Regel |
|---|---|
| Geheugen | Machines die starten moeten passen in het vrije geheugen van de server, met 10% over voor de server zelf. |
| Schijf | Niet bij kopieën. De schijven samen moeten passen op de opslag, met 10% over. |
| Waarschuwing | Krijgen alle machines samen meer geheugen dan de server heeft, dan staat er een waarschuwing op de kaart. |

Een kopie waarbij de AI geen geheugen of processors noemt, telt met die van het sjabloon: ook dat moet binnen de
grenzen blijven.

Past het niet, dan komt er geen voorstel. Raakt de server tijdens het aanmaken vol, dan stopt de reeks. Dit werkt
alleen als het token het geheugen van de server mag zien (de regel met `/nodes` in de [rechten](proxmox-handmatig.md#ai-opdrachten)). De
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

| Onderwerp | Uitleg |
|---|---|
| Welke voorstellen | De controle geldt voor elk voorstel: van de assistent, via MCP, via de API en voor locaties met een agent. |
| Geen antwoord | Is de controle aan en antwoordt het model niet of onleesbaar, dan komt er **geen** voorstel. |
| Wat het model krijgt | Het model van de controle krijgt de laatste vragen van de gebruiker, de namen, de wijzigingen en het script. Wachtwoorden, e-mailadressen en de uitvoer van scripts krijgt het niet. Het heeft geen gereedschap. |
| Wat de eerste AI ziet | De AI die voorstelt, ziet de regels van de controle niet en kan ze niet wijzigen. Het krijgt wel de reden van een afkeuring. |
| Beperking | Een tweede AI kan zich ook vergissen. Ze komt bovenop de vaste regels hieronder en vervangt de beheerder niet. |

De regels staan apart in [server/review/](../server/review/): de criteria in `criteria.py`, de instructie in
`instructions.py`.

## Wat vaststaat

| Onderwerp | Regel |
|---|---|
| Voorstellen | Een AI kan alleen voorstellen. Een gereedschap om goed te keuren of uit te voeren bestaat niet, welk merk of model er ook gekoppeld is. |
| Goedkeuren | Kan alleen een ingelogde beheerder, met de knop. Zonder login staat de functie uit. |
| Uitvoeren | Uitgevoerd wordt precies wat in het voorstel staat, één keer, binnen 10 minuten. |
| Nieuwe containers | Nieuwe containers zijn altijd **unprivileged**, zonder koppelingen met de server. `nesting` staat aan, zoals Proxmox zelf standaard doet; nieuwere systemen zoals Debian 13 hebben dat nodig. Alleen in het formulier kan een beheerder het uitvinken. |
| Wachtwoorden | De gebruikersnaam en het wachtwoord typt de beheerder bij het goedkeuren. De AI ziet ze niet en de monitor bewaart het wachtwoord niet. |
| Schijven | Een schijf van een bestaande machine wordt alleen **groter**, nooit kleiner of verwijderd. Bij een VM moet de partitie daarna in de VM zelf nog vergroot worden. |
| Naam typen | Bij een grotere schijf, terugzetten naar een momentopname en een script in een bestaande container typt de beheerder eerst de naam van de machine. **Na terugzetten is alles van na die momentopname weg.** |
| Verwijderen | **Verwijderen** kan alleen bij containers en VM's die de monitor zelf heeft aangemaakt en die uit staan. Jij typt bij één container zijn naam, bij meer `verwijder` met het aantal (bijvoorbeeld `verwijder 12`). Dit kan niet ongedaan gemaakt worden; back-ups blijven bestaan. De monitor herkent zijn eigen machines aan de netwerkkaart, zodat een andere machine die later hetzelfde nummer krijgt blijft staan. |
| Uitzetten | Bij **hard uitzetten**, bij het uitzetten van een machine met de tag `always-on`, en bij het weghalen van die tag, typt de beheerder eerst de naam van de machine. |
| `ai-protected` | Een machine met de tag `ai-protected` blijft altijd buiten bereik. Bij tags maken hoofdletters niet uit. |
| `ai-no-delete` | Een machine met de tag `ai-no-delete` kan niet verwijderd worden via de monitor. Aan/uit, back-up en de rest blijven werken. In Proxmox zelf kun je ze wel verwijderen; wil je dat ook tegenhouden, zet dan bij de machine **Options → Protection** aan. |
| `ai-`-tags | Tags die met `ai-` beginnen, kan een AI **geven** (op de kaart, die jij goedkeurt), maar nooit **weghalen**. Andere tags haalt ze weg als je erom vraagt. |
| VLAN | Een VLAN wijzigen kan alleen naar de [toegelaten VLAN's](#vlans-laten-wijzigen-mag-hoeft-niet), nooit bij de tag `ai-no-vlan`, en de beheerder typt eerst de naam van de machine. |
| Iets veranderd | Is er tussen voorstel en goedkeuring iets veranderd aan de machine, dan wordt er niets uitgevoerd. |
| Logboek | De voorstellen blijven bewaard, met wie ze goedkeurde. Wordt de monitor herstart terwijl er een wordt uitgevoerd, dan staat dat daarna op mislukt: kijk in Proxmox wat er al gebeurd is. |

Een AI die zelf een token of wachtwoord van Proxmox heeft, of via SSH op een server werkt, gaat buiten de
monitor om. Geef een AI dat niet.

## VLAN's laten wijzigen (mag, hoeft niet)

Vul onder **Instellingen → AI** in welke VLAN's de AI mag kiezen, met `0` voor "geen VLAN", bijvoorbeeld `0, 10`.
Dat werkt meteen. Wil je de lijst vastzetten, zet haar dan in `server/.env`; de app toont haar dan alleen nog:

```
ACTIONS_VLANS=0,10
```

Een nieuwe container kan alleen in een VLAN uit deze lijst, of in geen VLAN. Is de lijst leeg, dan kan de AI geen
enkel VLAN wijzigen en komt een nieuwe container in geen VLAN. Geef een machine de tag `ai-no-vlan` om haar netwerk met rust te laten; de AI kan die tag nooit
weghalen.

| Onderwerp | Uitleg |
|---|---|
| Tag | De monitor zet in Proxmox ook de tag `vlan10` (met het nummer) op de machine, en past die aan bij een wijziging, zodat het VLAN daar zichtbaar is. Nieuwe machines in een VLAN krijgen de tag meteen. Daarvoor is `VM.Config.Options` nodig. Machines die al in een VLAN stonden, krijgen de tag pas bij een wijziging. |
| Bevestigen | Bij het goedkeuren typ je de naam van de machine, want ze kan hierdoor onbereikbaar worden. Denk ook aan de monitor zelf en de proxy. |
| Brug en switch | De brug moet in Proxmox op **VLAN aware** staan en de switch moet het VLAN doorlaten. De monitor past de brug en de switch niet aan. |
| Vast IP-adres | Staat het vast in de machine, dan verandert het niet mee. |
| Trunk | Een netwerkkaart met een trunk wordt niet aangeraakt. |
| Kaart | De kaart toont het nieuwe VLAN binnen een minuut. |
| DHCP | Bij een nieuwe container in een VLAN komt het adres via DHCP. Deelt niemand in dat VLAN adressen uit, dan lukt het inrichten (gebruiker of script) niet. Het voorstel waarschuwt daarvoor, en ook als de brug niet op **VLAN aware** staat. |

De rol moet `VM.Config.Network` hebben en het token `PVESDNUser` op `/sdn/zones/localnetwork`, zie de
[rechten](proxmox-handmatig.md#ai-opdrachten).

## Een script in een bestaande container

Met `ACTIONS_SCRIPTS=on` kan een AI ook een script voorstellen voor een container die al bestaat. Dat kan alleen
in een container die jij zelf openzet. Begin met een container waar niets belangrijks op staat.

1. In de monitor: **Instellingen → Verbindingen → Scripts in bestaande containers**. Kies de container en kopieer
   de regel met de publieke sleutel van de monitor.
2. Plak die in de shell van de Proxmox-server die erbij staat. In de container moet een SSH-server draaien, zoals in
   de Debian-templates.
3. Geef de container in Proxmox de tag `ai-scripts`. Een AI kan die tag alleen voorstellen (jij keurt goed) en nooit weghalen.
4. Geef het token rechten op de container, zie [Bestaande machines laten beheren](proxmox-handmatig.md#bestaande-machines-laten-beheren-mag-hoeft-niet).

Daarna kun je vragen: "installeer nginx op test-01". Het hele script staat op de kaart, je typt de naam van de
container en de uitvoer zie alleen jij.

| Onderwerp | Uitleg |
|---|---|
| Bereikbaar | De container moet draaien en de monitor moet hem over het netwerk kunnen bereiken. |
| SSH-sleutel | Bij de eerste keer onthoudt de monitor de SSH-sleutel van de container. Antwoordt er later een andere, dan wordt er niets uitgevoerd. Die eerste keer kan hij niet controleren of het de juiste machine is. |
| Dichtzetten | Haal de tag `ai-scripts` weg, en haal de sleutel uit `/root/.ssh/authorized_keys`. |

## Gebruiker en wachtwoord van een nieuwe container

| Gebruikersnaam | Wat er gebeurt |
|---|---|
| Leeg (of `root`) | `root` krijgt het wachtwoord |
| Bijvoorbeeld `jan` | `jan` wordt een gewone gebruiker met dat wachtwoord. `root` krijgt alleen een wachtwoord als je er apart een invult |

Laat je dat veld leeg, dan gaat beheren als `root` in de shell van de Proxmox-server, met `pct enter <nummer>`.
Een eigen wachtwoord voor `root` werkt in de console, niet via SSH (zo staat Debian standaard ingesteld).

Proxmox kan zelf geen gebruiker aanmaken. De monitor logt daarom één keer via SSH in op de nieuwe container,
met een sleutel die alleen voor die machine bestaat, maakt de gebruiker aan en verwijdert de sleutel. Daarvoor:

| Nodig | Uitleg |
|---|---|
| Netwerk | De container start en de monitor kan hem bereiken (let op bij VLAN's) |
| SSH-server | Het besturingssysteem heeft er een, zoals de Debian-templates |
| Vertrouwd netwerk | Bij die eerste keer kan de monitor niet controleren of het echt de nieuwe container is die antwoordt. Gebruik dit niet op een netwerk waar onbekenden kunnen meeluisteren. |

Lukt het niet, dan staat er in het voorstel dat de container wel bestaat maar de gebruiker niet.

### Een account per machine, bijvoorbeeld per gebruiker

Maak je meer dan één container of VM in één voorstel, dan kies je op de kaart tussen **Eén account voor alle
machines** en **Een account per machine**.

Bij een account per machine plak je de namen, één per regel en evenveel als er machines zijn. `Zoë Van den Berg`
wordt de gebruiker `zoe-van-den-berg`. Laat je het veld leeg, dan zijn het `gebruiker01`, `gebruiker02`, ...

De monitor maakt voor elke gebruiker een wachtwoord van 12 tekens en toont na het goedkeuren **één keer** een
lijst met machine, IP-adres, gebruiker en wachtwoord. **Download die meteen:** de wachtwoorden worden nergens
bewaard, en na het herladen van de pagina zijn ze weg. Geen van beide AI's krijgt de namen of wachtwoorden.

| Onderwerp | Uitleg |
|---|---|
| IP-adres | Het IP-adres verschijnt in de lijst zodra de machine klaar is. Voor een VM is daarvoor de guest agent nodig (`ACTIONS_VM_SNIPPET`). |
| `root` in een container | Bij containers beheer je `root` dan via `pct enter <nummer>` op de server. |
| Kopieën | Dit kan niet bij kopieën van een sjabloon. |

## Meldregels en grenzen

Vraag bijvoorbeeld "mail me als gezinsbord uitvalt" of "meld opslag pas vanaf 95%". De AI stelt een
meldregel of nieuwe grenzen voor; er verandert pas iets na goedkeuring. Een regel met dezelfde
naam als een bestaande wijzigt die.

De AI ziet en kiest **geen e-mailadressen**.

| Meldregel | Ontvangers en push |
|---|---|
| Gewijzigd | Houdt zijn ontvangers en pushmeldingen; push aanzetten doe je zelf |
| Nieuw | Gaat naar iedereen die al bij een andere regel staat; de kaart toont hoeveel adressen dat zijn |
| Nergens een adres | Je vult het zelf in onder **Instellingen** |
| Verwijderen | Kan een AI niet |

## Nog niet mogelijk

| Onderwerp | Wat niet kan |
|---|---|
| Scripts | Een script draaien in een bestaande VM, of in een kopie van een sjabloon. |
| Installeren | Een ISO vanzelf laten installeren waarvoor geen installer is (zelf toevoegen kan: [installers.md](installers.md)), en een VM vanaf een ISO door een AI laten voorstellen. Zie de [studie](achtergrond/studie-vm-installatie.md). |
| Schijven | Een schijf verkleinen of toevoegen. |
| Netwerk | Aan het netwerk van een bestaande machine iets anders aanpassen dan het VLAN, zoals de brug of het IP-adres. |
| Herstellen | Een momentopname verwijderen, en een back-up terugzetten. |
| Instellingen | Meldregels verwijderen, en de mailserver, ontvangers of verbindingen instellen. |
| Verwijderen | Machines verwijderen die niet door de monitor zijn aangemaakt: dat gebeurt met de hand in Proxmox. |
| Agentlocaties | Op een locatie met een agent: meldregels en grenzen, en voorstellen via `/mcp` of de HTTP-API. Wat daar wel kan, zie [agent.md](agent.md#voorstellen-uitvoeren-op-de-locatie-optioneel). |
