# AI-opdrachten met goedkeuring

Een AI zet een wijziging in Proxmox klaar als **voorstel**. Er gebeurt pas iets als een beheerder in de webpagina op
**Goedkeuren en uitvoeren** klikt.

```mermaid
flowchart LR
    V[Jij vraagt] --> A[AI maakt een voorstel] --> K[Kaart in de webpagina] --> G[Beheerder keurt goed] --> U[Uitvoeren]
```

| Een voorstel komt van | Uitleg |
|---|---|
| De assistent in de webpagina | [assistent.md](assistent.md) |
| Een ander AI-programma via MCP | [mcp.md](mcp.md) |
| Het formulier, zonder AI | [machines.md](machines.md) |

Voorbeelden van vragen:

- "Maak 3 containers met Debian 13, 2 GB geheugen en 16 GB schijf, namen web"
- "Geef web 2 GB geheugen"
- "Zet test-01 op VLAN 10"
- "Verwijder test-01 en test-02"

| Onderwerp | Waar |
|---|---|
| Aanzetten | [Instellen](#instellen) · [rechten in Proxmox](proxmox-rechten.md) |
| Een voorstel behandelen | [Gebruiken](#gebruiken) |
| Wat kan en wat niet | [Wat de AI kan voorstellen](#wat-de-ai-kan-voorstellen) · [Wat de monitor niet doet](#wat-de-monitor-niet-doet) |
| Veiligheid | [Wat vaststaat](#wat-vaststaat) · [Grenzen](#grenzen-en-controle-op-ruimte) · [Tweede AI](#controle-door-een-tweede-ai-mag-hoeft-niet) |
| Nieuwe machines maken | [machines.md](machines.md) |

<details>
<summary>Wat op een echte Proxmox beproefd is</summary>

| Beproefd | |
|---|---|
| Maken | containers en VM's (ook meerdere tegelijk), een sjabloon kopiëren |
| Installeren | automatisch, en een AI die Ubuntu Desktop installeert (één keer) |
| Beheren | scripts, momentopname maken en terugzetten, schijf vergroten, verwijderen |
| Locaties | een locatie met een agent |

</details>

## Instellen

AI-opdrachten staan standaard uit en werken alleen **met login** (voor MCP ook met `READ_KEY`).

**1. Proxmox:** maak de pool `ai`, de rol en een tweede token, met [één commando of met de
hand](proxmox-rechten.md). Dit token werkt alleen in de pool; het token waarmee de monitor uitleest blijft
alleen-lezen.

**2. Certificaat:** zet `pve-root-ca.pem` van die Proxmox in `server/certs/`.

**3. Monitor:** vul `server/.env` in:

```ini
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

**4. Starten:**

```sh
docker compose up -d
```

Het adres en het certificaat komen van `PROXMOX_URL` en `PROXMOX_CA_FILE`. Staan die er niet, vul dan
`ACTIONS_PROXMOX_URL` (en zo nodig `ACTIONS_CA_FILE`) in.

## Gebruiken

1. Vraag de AI wat er beschikbaar is, en daarna wat er moet gebeuren.
2. Open **Assistent**: een wachtend voorstel staat als kaart in het gesprek. Controleer elke regel.
3. Staat de [tweede AI](#controle-door-een-tweede-ai-mag-hoeft-niet) aan, lees dan ook haar oordeel op de kaart.
4. Kies bij nieuwe containers een wachtwoord van minstens 8 tekens, en als je wilt een
   [gebruikersnaam](#gebruiker-en-wachtwoord-van-een-nieuwe-container). Bij nieuwe VM's is een gebruikersnaam
   verplicht.
5. Klik op **Goedkeuren en uitvoeren** of **Afwijzen**.

Wat voorbij is, vind je onder **Geschiedenis**. Zonder eigen AI-model heet de knop **Voorstellen**.

| Tijdens en na het uitvoeren | |
|---|---|
| Resultaat | Per machine staat erbij of het gelukt is, met de waarschuwingen van Proxmox. |
| Fout | De reeks stopt. De kaart noemt welke machines niet meer zijn uitgevoerd. |
| Grote reeks | Loopt op de achtergrond, één voor één of een paar [tegelijk](#grenzen-en-controle-op-ruimte). Het venster mag dicht. |
| Voortgang | Een groene balk, de machines die bezig zijn, die nog wachten en **hoelang het al bezig is**. Bij één tegelijk zie je ook elke stap. |

## Wat de AI kan voorstellen

**Nieuwe machines**

| Voorstel | Wat gekozen wordt |
|---|---|
| Nieuwe containers | besturingssysteem, aantal, naam, geheugen, processors, schijf, VLAN, starten |
| [Nieuwe Linux-VM's](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet) | beeld, aantal, naam, geheugen, processors, schijf, VLAN, starten, script |
| Kopieën van een sjabloon (VM of container) | sjabloon, aantal, naam, geheugen, processors, starten |

Alleen via het formulier, niet door een AI:

| Voorstel | Wat gekozen wordt |
|---|---|
| [Lege VM's om zelf te installeren](machines.md#zelf-installeren-vanaf-een-iso) | ISO, aantal, naam, geheugen, processors, schijf, VLAN, starten |
| [Linux dat zichzelf installeert](machines.md#automatisch-installeren) | ISO, aantal, naam, geheugen, processors, schijf, VLAN, toetsenbord |

**Bestaande machines**

| Voorstel | Wat de AI mag kiezen |
|---|---|
| Aan of uit | starten, netjes afsluiten, herstarten, hard uitzetten |
| Instellingen | geheugen en processors (op de kaart: oud → nieuw) |
| Grotere schijf | de machine en de nieuwe grootte; alleen de systeemschijf, hoogstens de [schijfgrens](#grenzen-en-controle-op-ruimte) erbij |
| [VLAN](#vlans-laten-wijzigen-mag-hoeft-niet) | de machines en een VLAN uit de toegelaten lijst, of geen VLAN |
| Tags | toevoegen en weghalen; een tag die met `ai-` begint alleen toevoegen |
| Momentopname (snapshot) | welke machines en de naam; verwijderen niet |
| Terugzetten | de machine en een momentopname die er al is |
| Nu een back-up maken | welke machines; de opslag komt uit de instellingen, oudere back-ups blijven staan |
| [Script in een container](#een-script-in-een-bestaande-container) | het script, voor één container die jij hebt opengezet |
| Verwijderen | alleen containers en VM's die de monitor zelf aanmaakte en die uit staan |

**Meldingen**

| Voorstel | Wat de AI mag kiezen |
|---|---|
| [Meldregel toevoegen of wijzigen](#meldregels-en-grenzen) | naam, soorten problemen, locaties, tags, wachttijd, mail en webhook |
| Grenzen voor meldingen | vanaf welk percentage geheugen en opslag "vol" zijn |

De opslag en de netwerkbrug komen uit de instellingen, niet van de AI.

## Grenzen en controle op ruimte

### Hoeveel in één voorstel

Een beheerder stelt dit in onder **Instellingen → AI**:

| Grens | Standaard | Hoogst instelbaar | Vastzetten in `server/.env` |
|---|---|---|---|
| Machines per voorstel | 20 | 200 | `ACTIONS_MAX_MACHINES` |
| Geheugen per machine | 8 GB (minstens 128 MB) | 1024 GB | `ACTIONS_MAX_MEMORY_GB` |
| Processors per machine | 4 | 128 | `ACTIONS_MAX_CORES` |
| Schijf per machine, en hoeveel een schijf in één keer groeit | 64 GB | 4096 GB | `ACTIONS_MAX_DISK_GB` |
| Machines tegelijk aanmaken | 1 | 20 | `ACTIONS_MAX_PARALLEL` |

Wat in `server/.env` vaststaat, toont de app alleen nog. Een AI kan de grenzen niet veranderen.

### Tegelijk aanmaken

Dit bepaalt hoeveel nieuwe machines van één voorstel naast elkaar worden ingericht of geïnstalleerd.

| Opslag | Goede waarde |
|---|---|
| Gewone harde schijven | 1 of 2 |
| SSD's | 5 tot 10 |

Rekenvoorbeeld: 20 VM's van elk 15 minuten duren één voor één 20 × 15 = 300 minuten (5 uur). Met 5 tegelijk zijn
het 4 rondes, ongeveer 1 uur, als de schijven dat aankunnen. De nummers van de machines worden wel na elkaar
uitgedeeld. Mislukt er een, dan maken de bezige machines hun werk af en begint er geen nieuwe.

### Past het?

Bij nieuwe containers, VM's en kopieën controleert de monitor dit bij het voorstel en opnieuw vóór elke machine:

| Controle | Regel |
|---|---|
| Geheugen | Machines die starten passen in het vrije geheugen van de server, met 10% over voor de server zelf. |
| Schijf | De schijven samen passen op de opslag, met 10% over. Niet bij kopieën. |
| Kopie zonder maten | Noemt de AI geen geheugen of processors, dan tellen die van het sjabloon: ook die blijven binnen de grenzen. |
| Waarschuwing | Krijgen alle machines samen meer geheugen dan de server heeft, dan staat dat op de kaart. |

Past het niet, dan komt er geen voorstel. Raakt de server tijdens het aanmaken vol, dan stopt de reeks.

| Goed om te weten | |
|---|---|
| Recht nodig | Het token moet het geheugen van de server mogen zien (de regel met `/nodes` in de [rechten](proxmox-handmatig.md#ai-opdrachten)). |
| Processor | De belasting wordt niet gecontroleerd. |
| Agentlocatie | Dit gaat over de Proxmox die de monitor zelf bereikt. Voor een agent: [agent.md](agent.md#voorstellen-uitvoeren-op-de-locatie-optioneel). |

## Controle door een tweede AI (mag, hoeft niet)

Een tweede, liefst sterker model kijkt elk voorstel na voor een beheerder het te zien krijgt.

```mermaid
flowchart LR
    A[AI 1 stelt voor] --> B{AI 2 controleert}
    B -->|goed of twijfel| C[Beheerder drukt op de knop] --> D[Uitvoeren]
    B -->|afgekeurd| E[Niets klaargezet, AI 1 krijgt de reden]
    E -->|zolang er pogingen over zijn| A
```

### Aanzetten

In de browser:

1. Ga naar **Instellingen → AI → Controle door een tweede AI**.
2. Vink de controle aan en vul het model in. Zonder eigen URL gelden het adres en de sleutel van de assistent.
3. Klik op **Testen** en sla op.

Of in `server/.env`; dan kan niemand het in de browser uitzetten:

```ini
REVIEW_MODEL=naam-van-het-sterkere-model
# Leeg: dezelfde server en sleutel als AI_URL.
REVIEW_URL=
REVIEW_KEY=
# Hoe vaak afgekeurd mag worden voor de AI moet stoppen: 1 tot 10, standaard 3.
REVIEW_MAX_ATTEMPTS=3
```

### Waarop ze controleert

| Criterium | Vraag |
|---|---|
| Klopt met de vraag | Doet het voorstel wat gevraagd is, niet meer en niet minder? |
| Juiste machines | Geen machine die niet bedoeld is? |
| Impact | Gaat er data verloren of valt er een dienst uit, en was dat gevraagd? |
| Script: gevaarlijke opdrachten | Wissen, downloaden en meteen uitvoeren, onbekende bronnen? |
| Script: toegang | Nieuwe gebruikers of sleutels, wachtwoorden, firewall uit, poorten open? |
| Netwerk | Een ander VLAN of anders bereikbaar dan bedoeld? |
| Verdachte tekst | Tekst in namen of scripts die de controle probeert te sturen? |
| Eigen regels | Alleen als je ze zelf invult, bijvoorbeeld "Nooit poort 23 openzetten". |

Elk criterium krijgt **goed**, **twijfel** of **afgekeurd** met een korte reden; het slechtste telt voor het geheel.
De kaart toont het oordeel. Een afgekeurd voorstel staat als **Afgekeurd door controle** in de lijst en niemand kan
het goedkeuren.

### Pogingen

De monitor telt, niet de AI. Is het maximum bereikt, dan wordt er niet meer gecontroleerd en moet de AI stoppen.

| Waar de vraag vandaan komt | Hoe er geteld wordt |
|---|---|
| Assistent | elke afkeuring binnen één vraag |
| MCP en API | per soort voorstel, binnen 10 minuten |

<details>
<summary>Wat de controle wel en niet te zien krijgt</summary>

| Onderwerp | Uitleg |
|---|---|
| Welke voorstellen | Allemaal: van de assistent, via MCP, via de API en voor locaties met een agent. |
| Geen antwoord | Antwoordt het model niet of onleesbaar, dan komt er **geen** voorstel. |
| Wat het model krijgt | De laatste vragen van de gebruiker, de namen, de wijzigingen en het script. |
| Wat het niet krijgt | Wachtwoorden, e-mailadressen en de uitvoer van scripts. Het heeft geen gereedschap. |
| Wat de eerste AI ziet | De reden van een afkeuring, niet de regels. Ze kan die ook niet wijzigen. |
| Beperking | Een tweede AI kan zich ook vergissen. Ze komt bovenop de vaste regels en vervangt de beheerder niet. |
| Regels aanpassen | In [server/review/](../server/review/): de criteria in `criteria.py`, de instructie in `instructions.py`. |

</details>

## Wat vaststaat

Deze regels staan in de code en gelden altijd.

**Voorstellen en goedkeuren**

| Onderwerp | Regel |
|---|---|
| Voorstellen | Een AI kan alleen voorstellen. Gereedschap om goed te keuren of uit te voeren bestaat niet, voor geen enkel merk of model. |
| Goedkeuren | Alleen een ingelogde beheerder, met de knop. Zonder login staat de functie uit. |
| Uitvoeren | Precies wat in het voorstel staat, één keer, binnen 10 minuten. |
| Iets veranderd | Is de machine intussen veranderd, dan wordt er niets uitgevoerd. |
| Logboek | Voorstellen blijven bewaard, met wie ze goedkeurde. Herstart de monitor tijdens het uitvoeren, dan staat het daarna op mislukt: kijk in Proxmox wat al gebeurd is. |

**Bevestigen door te typen**

| Bij | Wat de beheerder typt |
|---|---|
| Grotere schijf, terugzetten, script in een bestaande container, VLAN wijzigen | de naam van de machine |
| Hard uitzetten, en een machine met `always-on` uitzetten of die tag weghalen | de naam van de machine |
| Eén machine verwijderen | de naam |
| Meer machines verwijderen | `verwijder` met het aantal, bijvoorbeeld `verwijder 12` |

**Na terugzetten is alles van na die momentopname weg.** Verwijderen kan niet ongedaan gemaakt worden; back-ups
blijven bestaan.

**Machines**

| Onderwerp | Regel |
|---|---|
| Nieuwe containers | Altijd **unprivileged**, zonder koppelingen met de server. `nesting` staat aan, zoals Proxmox zelf standaard doet; Debian 13 en nieuwer hebben dat nodig. Alleen een beheerder kan het uitvinken, in het formulier. |
| Schijven | Een bestaande schijf wordt alleen **groter**. Bij een VM vergroot je daarna de partitie in de VM zelf. |
| Verwijderen | Alleen wat de monitor zelf maakte en wat uit staat. Hij herkent dat aan de netwerkkaart, dus een andere machine met later hetzelfde nummer blijft staan. |
| VLAN | Alleen naar de [toegelaten VLAN's](#vlans-laten-wijzigen-mag-hoeft-niet). |
| Wachtwoorden | De beheerder typt ze bij het goedkeuren. De AI ziet ze niet en de monitor bewaart het wachtwoord niet. |

**Tags die een machine beschermen** (hoofdletters maken niet uit)

| Tag | Gevolg |
|---|---|
| `ai-protected` | Altijd buiten bereik. |
| `ai-no-delete` | Niet verwijderen via de monitor. Aan/uit, back-up en de rest werken wel. |
| `ai-no-vlan` | Het VLAN blijft zoals het is. |
| alle `ai-`-tags | Een AI kan ze **geven** (jij keurt goed), maar nooit **weghalen**. Andere tags haalt ze weg als je erom vraagt. |

`ai-no-delete` houdt Proxmox zelf niet tegen. Wil je dat ook, zet dan bij de machine **Options → Protection** aan.

> Een AI die zelf een token of wachtwoord van Proxmox heeft, of via SSH op een server werkt, gaat buiten de monitor
> om. Geef een AI dat niet.

## VLAN's laten wijzigen (mag, hoeft niet)

Vul onder **Instellingen → AI** in welke VLAN's de AI mag kiezen, met `0` voor "geen VLAN", bijvoorbeeld `0, 10`.
Dat werkt meteen. Wil je de lijst vastzetten, zet ze dan in `server/.env`; de app toont ze dan alleen nog:

```ini
ACTIONS_VLANS=0,10
```

**Nodig:** `VM.Config.Network` op de rol en `PVESDNUser` op `/sdn/zones/localnetwork` voor het token, zie de
[rechten](proxmox-handmatig.md#ai-opdrachten).

| Situatie | Wat er gebeurt |
|---|---|
| Lege lijst | De AI kan geen VLAN wijzigen en een nieuwe container komt in geen VLAN. |
| Nieuwe container | Alleen in een VLAN uit de lijst, of in geen VLAN. |
| Tag `ai-no-vlan` | De AI laat het netwerk van die machine met rust. |
| Bevestigen | Je typt de naam, want de machine kan onbereikbaar worden. Denk ook aan de monitor zelf en de proxy. |

<details>
<summary>Aandachtspunten voor het netwerk</summary>

| Onderwerp | Uitleg |
|---|---|
| Brug en switch | De brug staat in Proxmox op **VLAN aware** en de switch laat het VLAN door. De monitor past die niet aan. |
| DHCP | Een nieuwe container in een VLAN krijgt zijn adres via DHCP. Deelt niemand daar adressen uit, dan lukt het inrichten (gebruiker of script) niet. Het voorstel waarschuwt, ook als de brug niet **VLAN aware** is. |
| Vast IP-adres | Staat het vast in de machine, dan verandert het niet mee. |
| Trunk | Een netwerkkaart met een trunk wordt niet aangeraakt. |
| Kaart | Toont het nieuwe VLAN binnen een minuut. |
| Tag `vlan10` | De monitor zet die (met het nummer) op de machine en past ze aan, zodat het VLAN in Proxmox zichtbaar is. Nodig: `VM.Config.Options`. Machines die al in een VLAN stonden, krijgen de tag pas bij een wijziging. |

</details>

## Een script in een bestaande container

Met `ACTIONS_SCRIPTS=on` kan een AI ook een script voorstellen voor een container die al bestaat, alleen als jij die
openzet. Begin met een container waar niets belangrijks op staat.

1. Ga naar **Instellingen → Verbindingen → Scripts in bestaande containers**, kies de container en kopieer de regel
   met de publieke sleutel van de monitor.
2. Plak die in de shell van de Proxmox-server die erbij staat. In de container draait een SSH-server, zoals in de
   Debian-templates.
3. Geef de container in Proxmox de tag `ai-scripts`.
4. Geef het token rechten op de container, zie
   [Bestaande machines laten beheren](proxmox-handmatig.md#bestaande-machines-laten-beheren-mag-hoeft-niet).

Daarna kun je vragen: "installeer nginx op test-01". Het hele script staat op de kaart, je typt de naam van de
container en de uitvoer zie alleen jij.

| Onderwerp | Uitleg |
|---|---|
| Bereikbaar | De container draait en de monitor bereikt hem over het netwerk. |
| SSH-sleutel | De monitor onthoudt de sleutel van de eerste keer. Antwoordt er later een andere, dan wordt er niets uitgevoerd. De eerste keer kan hij niet controleren of het de juiste machine is. |
| Dichtzetten | Haal de tag `ai-scripts` weg, en haal de sleutel uit `/root/.ssh/authorized_keys`. |

## Gebruiker en wachtwoord van een nieuwe container

| Gebruikersnaam | Wat er gebeurt |
|---|---|
| Leeg (of `root`) | `root` krijgt het wachtwoord. |
| Bijvoorbeeld `jan` | `jan` wordt een gewone gebruiker met dat wachtwoord. `root` krijgt alleen een wachtwoord als je er apart een invult. |

| `root` beheren | |
|---|---|
| Zonder eigen wachtwoord | In de shell van de Proxmox-server, met `pct enter <nummer>`. |
| Met een eigen wachtwoord | Werkt in de console, niet via SSH (zo staat Debian standaard ingesteld). |

Proxmox kan zelf geen gebruiker aanmaken. De monitor logt daarom één keer via SSH in op de nieuwe container, met een
sleutel die alleen voor die machine bestaat, maakt de gebruiker aan en verwijdert de sleutel.

| Daarvoor nodig | Uitleg |
|---|---|
| Netwerk | De container start en de monitor kan hem bereiken (let op bij VLAN's). |
| SSH-server | Het besturingssysteem heeft er een, zoals de Debian-templates. |
| Vertrouwd netwerk | De monitor kan die eerste keer niet controleren of echt de nieuwe container antwoordt. Gebruik dit niet waar onbekenden kunnen meeluisteren. |

Lukt het niet, dan staat in het voorstel dat de container wel bestaat maar de gebruiker niet.

### Een account per machine, bijvoorbeeld per gebruiker

Bij meer dan één container of VM kies je op de kaart **Eén account voor alle machines** of **Een account per
machine**. Voor een account per machine:

1. Plak de namen, één per regel en evenveel als er machines zijn. `Zoë Van den Berg` wordt `zoe-van-den-berg`.
   Leeg geeft `gebruiker01`, `gebruiker02`, ...
2. Keur goed. De monitor maakt voor elke gebruiker een wachtwoord van 12 tekens.
3. **Download de lijst meteen** (machine, IP-adres, gebruiker, wachtwoord). Ze verschijnt één keer: de wachtwoorden
   worden nergens bewaard.

| Onderwerp | Uitleg |
|---|---|
| IP-adres | Verschijnt zodra de machine klaar is. Voor een VM is de guest agent nodig (`ACTIONS_VM_SNIPPET`). |
| `root` in een container | Via `pct enter <nummer>` op de server. |
| Kopieën | Dit kan niet bij kopieën van een sjabloon. |
| AI | Geen van beide AI's krijgt de namen of wachtwoorden. |

## Meldregels en grenzen

Vraag bijvoorbeeld "mail me als gezinsbord uitvalt" of "meld opslag pas vanaf 95%". De AI stelt een meldregel of
nieuwe grenzen voor; er verandert pas iets na goedkeuring. Een regel met dezelfde naam wijzigt de bestaande.

De AI ziet en kiest **geen e-mailadressen**.

| Meldregel | Ontvangers en push |
|---|---|
| Gewijzigd | Houdt zijn ontvangers en pushmeldingen; push aanzetten doe je zelf. |
| Nieuw | Gaat naar iedereen die al bij een andere regel staat; de kaart toont hoeveel adressen dat zijn. |
| Nergens een adres | Vul het zelf in onder **Instellingen**. |
| Verwijderen | Kan een AI niet. |

## Wat de monitor niet doet

### Bewust niet

Deze grenzen beschermen je machines en gegevens.

| Wat niet | Waarom |
|---|---|
| Machines verwijderen die de monitor niet zelf maakte | Je eigen VM's en containers blijven buiten schot. |
| Een momentopname verwijderen | Daarmee verdwijnt een weg terug. Dat doe je zelf in Proxmox. |
| De brug of het IP-adres van een bestaande machine wijzigen | Een fout maakt de machine onbereikbaar. |
| Een AI de mailserver, ontvangers of verbindingen laten instellen | Zo krijgt een AI geen e-mailadressen of geheimen te zien. |
| Een AI meldregels laten verwijderen | Zo kan een AI geen waarschuwingen uitschakelen door ze weg te halen. |
| Een AI een installatie vanaf een ISO laten voorstellen | Dat start je zelf in het [formulier](machines.md#zelf-iets-aanmaken-met-het-formulier). |
| Meldregels en grenzen instellen via een agent | Die horen bij de monitor zelf. |

### Nog niet gebouwd

| Wat niet | Nu zelf doen |
|---|---|
| Een script draaien in een bestaande VM, of meegeven aan een kopie van een sjabloon | In de machine zelf. |
| Een schijf toevoegen | In Proxmox. |
| Een back-up terugzetten | In Proxmox. |
| Voorstellen voor een agentlocatie via `/mcp` of de HTTP-API | Via de [assistent of het formulier](agent.md#voorstellen-uitvoeren-op-de-locatie-optioneel). |

Een schijf **verkleinen** kan niet, ook niet in Proxmox zelf.
