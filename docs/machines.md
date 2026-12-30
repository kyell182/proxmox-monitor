# Nieuwe machines maken

Containers, VM's en kopieën: ingevuld in een formulier of door een AI voorgesteld. In beide gevallen ontstaat een
[voorstel](opdrachten.md) dat een beheerder goedkeurt. Eerst moeten [AI-opdrachten](opdrachten.md#instellen)
aanstaan.

| Wat je wil | Waar | Extra nodig |
|---|---|---|
| Een container of kopie | [Formulier](#zelf-iets-aanmaken-met-het-formulier) | niets; een kopie vraagt een [eigen sjabloon](#een-eigen-sjabloon-mag-hoeft-niet) |
| Een Linux-VM in enkele minuten | [Cloud-image](#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet) | een beeld in Proxmox |
| Zelf de installatie doorlopen | [Vanaf een ISO](#zelf-installeren-vanaf-een-iso) | een ISO |
| Een ISO die zichzelf installeert | [Automatisch installeren](#automatisch-installeren) | `INSTALL_URL` |
| Een ISO zonder antwoordbestand | [De AI laten installeren](#de-ai-laten-installeren-experimenteel) | een model met vision, experimenteel |
| Software en instellingen erbij | [Scripts](#een-machine-meteen-laten-inrichten-scripts) | `ACTIONS_SCRIPTS=on` |

## Zelf iets aanmaken met het formulier

Voor nieuwe machines hoef je niets te typen aan de AI. Open **Assistent** → **Nieuw**, of klik in een leeg gesprek
op **+ Linux-VM**, **+ Vanaf ISO**, **+ Container** of **+ Kopie**.

```mermaid
flowchart LR
    F[Formulier invullen] --> C[Grenzen en ruimte] --> T[Tweede AI, als ze aanstaat] --> K[Kaart] --> G[Jij keurt goed]
```

Het formulier maakt **alleen een voorstel**. Er gebeurt niets tot een beheerder de kaart goedkeurt.

**Netwerk**, **Software**, **Extra** en **Tags** zijn ingeklapt; achter elke titel staat wat je er gekozen hebt.

| Onderdeel | Veld | Uitleg |
|---|---|---|
| Altijd in beeld | Beeld, besturingssysteem of sjabloon | wat in Proxmox klaarstaat. Zet je er een bij, dan staat het in de lijst |
|  | Aantal en naam | één machine heet precies zoals je typt; meer dan één geeft `naam-01`, `naam-02`, ... |
|  | Geheugen, processors, schijf | binnen de grenzen. Bij een kopie laat je een veld leeg om dat van het sjabloon te houden |
|  | Minimumgeheugen | alleen bij VM's (ballooning): wordt het geheugen van de server krap (standaard boven 80%), dan mag Proxmox geheugen van de VM terugnemen tot aan dit minimum. Leeg: de VM houdt alles. Het maakt de VM niet sneller, en de controle of het past rekent met het volle geheugen. Windows heeft hiervoor het VirtIO-stuurprogramma nodig |
| Netwerk | VLAN | een VLAN uit de [toegelaten lijst](opdrachten.md#vlans-laten-wijzigen-mag-hoeft-niet), of geen. Een kopie houdt het netwerk van het sjabloon |
|  | Adres | **Automatisch (DHCP)** of **Vast adres**, zie [hieronder](#een-vast-adres-geven). Niet bij zelf installeren vanaf een ISO: daar vul je het in het installatieprogramma in |
| Software | Pakketten | namen met een spatie ertussen, bv. `nginx git htop`. Bij een vermoedelijke tikfout van een bekend pakket vraagt het formulier of je iets anders bedoelde |
|  | Eigen script | draait als root, na de pakketten en het toetsenbord |
|  | Script uit bestand | vult **Eigen script** met een bestand (`.sh`), bijvoorbeeld een script dat een collega je bezorgt. Je kunt het nog lezen en aanpassen; regeleinden van Windows worden omgezet |
| Extra | CT- of VM-nummer | leeg = Proxmox kiest. Vul je er een in (100 of hoger), dan krijgt de eerste machine dat nummer en tellen de volgende door; een bezet nummer wordt geweigerd |
|  | Toetsenbord | alleen bij een Linux-VM, standaard Belgisch (azerty). Geldt voor de console en de desktop. Het wordt na de pakketten met het script ingesteld, dus je typt de machinenaam om te bevestigen. Bij **Vanaf ISO** kies je het in het installatieprogramma zelf, behalve bij automatisch installeren |
|  | Nesting aan | alleen bij een container, standaard aan. Uitzetten is strenger, maar dan werken nieuwere systemen zoals Debian 13 niet goed en draait Docker niet. Een AI-model kiest dit niet |
|  | Meteen starten | standaard aan. Uit kan alleen zonder pakketten of script, en niet bij een installatie die vanzelf verloopt of door een AI |
| Tags | Tags | klik aan (`always-on`, `important`, `no-backup`, `ai-no-delete`, `ai-protected`, ...), vul **Mag weg na** (`until-`) of **Van wie** (`owner-`) in, of typ eigen tags zoals `project-x`. Ze staan op de kaart en komen bij de tags van het VLAN of het sjabloon |

Onderaan staat of het past, bijvoorbeeld `Past: 21 van 23 GB schijf`: 3 VM's × 7 GB = 21 GB. De monitor houdt
10% van de server en de opslag vrij, en controleert dit opnieuw bij het voorstel en vóór elke machine.

Heeft een nieuwe VM een script (ook alleen door de toetsenbordkeuze), dan krijgt ze de tijdzone van de
Proxmox-server; een cloud-image staat anders op UTC.

Een installatiescript krijgt 30 minuten; een desktop installeren duurt op harde schijven al snel meer dan tien.

**Toetsenbord, pakketten en scripts** staan alleen in het formulier als `ACTIONS_SCRIPTS=on` staat (voor een VM ook
`ACTIONS_VM_SNIPPET`). De monitor maakt van de pakketnamen zelf de opdracht. Die staat als script op de kaart, dus je typt de machinenaam
om te bevestigen. Bij **Vanaf ISO** staan pakketten en scripts alleen als je automatisch installeren aanvinkt.

| Systeem | Opdracht |
|---|---|
| Debian, Ubuntu | `apt-get` |
| Alpine | `apk` |
| Fedora, Rocky, Alma | `dnf` |
| Arch | `pacman` |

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

| Onderwerp | Regel |
|---|---|
| Starten | Een script vraagt **Meteen starten**: op een machine die uit staat kan niets draaien. |
| Mislukt script | **Mislukt het script, dan blijft de machine bestaan**, deels ingericht. De uitvoer staat op de kaart. Pas het script aan en verwijder de machine voor je opnieuw probeert. Bij meerdere machines begint er geen nieuwe. |
| Geen script | Een kopie van een sjabloon en een ISO die je met de hand doorloopt, krijgen geen script. |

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

## Voorinstellingen

Een voorinstelling is een ingevuld formulier met een naam, bijvoorbeeld *Webserver voor de les*.

| Actie | Hoe |
|---|---|
| Bewaren | Vul het formulier in, klik onderaan op **Deze instellingen bewaren**, typ een naam en klik **Bewaar**. Dezelfde naam vervangt de oude. |
| Gebruiken | Kies het in de lijst, pas aan wat nodig is en klik **Voorstel maken**. |
| Verwijderen | Kies het en klik **Verwijder voorinstelling**. |

Voorinstellingen staan op de server, dus elke beheerder ziet dezelfde. Er staat nooit een wachtwoord in. Zet ook geen
wachtwoord in een eigen script, want dat wordt mee bewaard.

## Een eigen sjabloon (mag, hoeft niet)

Maak een VM of container zoals de kopieën moeten beginnen, zet hem in de pool `ai`, geef hem de tag
`ai-template` en kies **Convert to template**.

Alle kopieën hebben **dezelfde wachtwoorden** als het sjabloon.

Proxmox maakt geen sjabloon van een machine met momentopnames: verwijder die eerst onder **Snapshots**.

## Nieuwe VM's uit een cloud-image (mag, hoeft niet)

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
pveum role modify AiMachines --append 1 --privs "VM.Config.Cloudinit VM.Config.CDROM \
  VM.Config.HWType VM.GuestAgent.Audit"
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

## Zelf installeren vanaf een ISO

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

## Automatisch installeren

Dezelfde installatie van nul, maar zonder te klikken, voor meerdere VM's, na elkaar of een paar tegelijk. Bij een
ISO die de monitor kent, staat dit **standaard aan**.

### Zo werkt het: opstarten van de ISO, niet via PXE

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
pveum role modify AiMachines --append 1 --privs "VM.Config.CDROM VM.Config.HWType \
  VM.GuestAgent.Audit VM.Console"
```

3. In `server/.env`: `INSTALL_URL=http://<adres-van-de-monitor>:8099`.
4. In `.env`: `:docker-compose.install.yml` achteraan `COMPOSE_FILE`, en daarna `docker compose up -d`.

**Gebruiken:** **Vanaf ISO** → kies de ISO (**Automatisch installeren** staat aan) → kies het toetsenbord →
**Voorstel maken**. Blijf in de console van het toetsenbord af terwijl de monitor typt. Op
de kaart kies je het account: zelf een naam en wachtwoord, of **een account per machine** met een lijst om te
downloaden. Die gebruiker mag `sudo`; `root` krijgt geen wachtwoord.

Elke VM krijgt:

| Instelling | Waarde |
|---|---|
| Taal | Engels |
| Toetsenbord | het gekozen toetsenbord |
| Tijdzone | die van de Proxmox-server |
| Schijf | de hele eerste schijf (`/dev/sda`) |
| Software | OpenSSH en de guest agent, geen grafisch bureaublad |

| Goed om te weten | Uitleg |
|---|---|
| Rocky en AlmaLinux 10 | Vragen een processor van het niveau x86-64-v3; de monitor zet de VM op dat type, en op een oudere server start ze niet. Neem daar versie 9 |
| Duur | Ongeveer een kwartier per VM, op harde schijven langer. Dat is een **schatting**: na een geslaagde installatie onthoudt de monitor de duur, en de kaart schat de volgende keer op basis van de laatste vijf met dezelfde installer en opslag |
| Tegelijk | Hoeveel VM's naast elkaar installeren, stel je in bij de [grenzen](opdrachten.md#grenzen-en-controle-op-ruimte) |
| Herstarten | De monitor wordt in die tijd beter niet herstart |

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

### Pakketten, een eigen script en SSH

Dit vraagt `ACTIONS_SCRIPTS=on` en `INSTALL_URL` (dezelfde als bij automatisch installeren). Na het herstarten
meldt de AI zich aan en opent een terminal. Daar typt de monitor **één regel** die het script ophaalt en met `sudo`
uitvoert; de AI noemt alleen de plaats en kent de regel niet. Voor die regel, en voor het wachtwoord van
`sudo`, kijkt de monitor met een aparte vraag of er echt een terminal voor staat: anders typt hij niets, zodat
de regel niet in een browser of zoekveld belandt. Het blijft het oordeel van een AI, geen garantie.

| Onderwerp | Uitleg |
|---|---|
| Controle | Het script staat op de kaart, de reviewer controleert het en je typt de naam ter bevestiging. |
| Resultaat | De VM meldt zelf of het **gelukt of mislukt** is. De uitvoer blijft in de VM, in `/var/log/monitor-script.log`. |
| SSH-server | Een **SSH-server** vink je bij Debian aan in het installatieprogramma. Bij andere systemen zet de monitor ze in het script. |
| Netwerk | De VM moet `INSTALL_URL` en de pakketbronnen kunnen bereiken. |

**Geprobeerd**, telkens één keer: Ubuntu Desktop met SSH-server en script via de monitor (29 december 2026), Debian
alleen als proefscript. De controle op een terminal kwam er daarna bij en is nog niet op een echte server
geprobeerd. Windows en andere systemen zijn niet geprobeerd.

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

| Onderwerp | Uitleg |
|---|---|
| Aanzetten | Zet het aan met `ACTIONS_SCRIPTS=on` in `server/.env`. Standaard staat het uit. |
| Op de kaart | Het **hele script** staat op de kaart. Wat daar staat, is exact wat draait. **Lees het**: de uitleg van de AI kan afwijken van wat het script doet. |
| Bevestigen | Je typt de naam van de eerste machine om te bevestigen. |
| Meer machines | Bij meer machines gaat het één voor één, of met zoveel tegelijk als bij de [grenzen](opdrachten.md#grenzen-en-controle-op-ruimte) staat. Stopt een script met een fout, dan begint er geen nieuwe machine. |
| Uitvoer | Wat het script toont, zie alleen jij. De AI krijgt het niet, want er kunnen wachtwoorden in staan. |
| Bewaren | Het script en de uitvoer (de laatste 4000 tekens) blijven bewaard bij het voorstel. |

Een script kan alles binnen die machine, ook het netwerk op waar ze in zit. Zet proefmachines
liefst op een eigen VLAN.

## Oefeningen met bewuste fouten (voor opleidingen)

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
