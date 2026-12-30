# Nieuwe machines maken

Containers, VM's en kopieën: ingevuld in een formulier of voorgesteld door een AI. Beide geven een
[voorstel](opdrachten.md) dat een beheerder goedkeurt.

**Eerst nodig:** [AI-opdrachten](opdrachten.md#instellen) staan aan.

| Wat je wil | Waar | Extra nodig |
|---|---|---|
| Een container | [Formulier](#zelf-iets-aanmaken-met-het-formulier) | niets |
| Een kopie | [Formulier](#zelf-iets-aanmaken-met-het-formulier) | een [eigen sjabloon](#een-eigen-sjabloon-mag-hoeft-niet) |
| Een Linux-VM in enkele minuten | [Cloud-image](#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet) | een beeld in Proxmox |
| Zelf de installatie doorlopen | [Vanaf een ISO](#zelf-installeren-vanaf-een-iso) | een ISO |
| Een ISO die zichzelf installeert | [Automatisch installeren](#automatisch-installeren) | `INSTALL_URL` |
| Een ISO zonder antwoordbestand | [De AI laten installeren](#de-ai-laten-installeren-experimenteel) | een model met vision, experimenteel |
| Software en instellingen erbij | [Scripts](#een-machine-meteen-laten-inrichten-scripts) | `ACTIONS_SCRIPTS=on` |

## Zelf iets aanmaken met het formulier

1. Open **Assistent** → **Nieuw**. In een leeg gesprek kan het ook met **+ Linux-VM**, **+ Vanaf ISO**,
   **+ Container** of **+ Kopie**.
2. Vul het formulier in. Onderaan staat of het past.
3. Klik op **Voorstel maken** en keur de kaart goed.

```mermaid
flowchart LR
    F[Formulier invullen] --> C[Grenzen en ruimte] --> T[Tweede AI, als ze aanstaat] --> K[Kaart] --> G[Jij keurt goed]
```

Het formulier maakt **alleen een voorstel**. Er gebeurt niets tot een beheerder de kaart goedkeurt.

### De velden

Altijd in beeld:

| Veld | Uitleg |
|---|---|
| Beeld, besturingssysteem of sjabloon | Wat in Proxmox klaarstaat. Zet je er een bij, dan staat het in de lijst. |
| Aantal en naam | Eén machine heet precies zoals je typt; meer dan één geeft `naam-01`, `naam-02`, ... |
| Geheugen, processors, schijf | Binnen de [grenzen](opdrachten.md#grenzen-en-controle-op-ruimte). Bij een kopie: leeg = zoals het sjabloon. |
| Minimumgeheugen | Alleen bij VM's, zie [hieronder](#minimumgeheugen). |

**Netwerk**, **Software**, **Extra** en **Tags** zijn ingeklapt. Achter elke titel staat wat je er gekozen hebt.

| Netwerk | Uitleg |
|---|---|
| VLAN | Een VLAN uit de [toegelaten lijst](opdrachten.md#vlans-laten-wijzigen-mag-hoeft-niet), of geen. Een kopie houdt het netwerk van het sjabloon. |
| Adres | **Automatisch (DHCP)** of [**Vast adres**](#een-vast-adres-geven). |

| Software | Uitleg |
|---|---|
| Pakketten | Namen met een spatie ertussen, bijvoorbeeld `nginx git htop`. Lijkt een naam op een tikfout, dan vraagt het formulier of je iets anders bedoelde. |
| Eigen script | Draait als root, na de pakketten en het toetsenbord. |
| Script uit bestand | Vult **Eigen script** met een `.sh`-bestand, bijvoorbeeld van een collega. Je kunt het nog aanpassen; regeleinden van Windows worden omgezet. |

| Extra | Uitleg |
|---|---|
| CT- of VM-nummer | Leeg = Proxmox kiest. Anders 100 of hoger: de eerste machine krijgt het, de volgende tellen door. Een bezet nummer wordt geweigerd. |
| Toetsenbord | Alleen bij een Linux-VM, standaard Belgisch (azerty), voor console en desktop. |
| Nesting aan | Alleen bij een container, standaard aan. |
| Meteen starten | Standaard aan. |

<details>
<summary>Wanneer Toetsenbord, Nesting en Meteen starten anders werken</summary>

| Veld | Goed om te weten |
|---|---|
| Toetsenbord | Het wordt na de pakketten met het script ingesteld, dus je typt de machinenaam om te bevestigen. Bij **Vanaf ISO** kies je het in het installatieprogramma zelf, behalve bij automatisch installeren. |
| Nesting aan | Uitzetten is strenger, maar dan werken nieuwere systemen zoals Debian 13 niet goed en draait Docker niet. Een AI-model kiest dit niet. |
| Meteen starten | Uit kan alleen zonder pakketten of script, en niet bij een installatie die vanzelf verloopt of door een AI. |

</details>

| Tags | Uitleg |
|---|---|
| Aanklikken | `always-on`, `important`, `no-backup`, `ai-no-delete`, `ai-protected`, ... |
| Invullen | **Mag weg na** (`until-`) en **Van wie** (`owner-`) |
| Zelf typen | Eigen tags zoals `project-x` |

De tags staan op de kaart en komen bij de tags van het VLAN of het sjabloon.

### Minimumgeheugen

Met een minimum (ballooning) mag Proxmox geheugen van de VM terugnemen als het geheugen van de server krap wordt
(standaard boven 80%), tot aan dat minimum. Leeg: de VM houdt alles.

| Goed om te weten | |
|---|---|
| Snelheid | De VM wordt er niet sneller van. |
| Past het? | De controle rekent met het volle geheugen. |
| Windows | Heeft hiervoor het VirtIO-stuurprogramma nodig. |

### Past het?

Onderaan het formulier staat bijvoorbeeld `Past: 21 van 23 GB schijf`: 3 VM's × 7 GB = 21 GB. De monitor houdt
10% van de server en de opslag vrij, en controleert dit opnieuw bij het voorstel en vóór elke machine.

### Pakketten en scripts

De velden voor toetsenbord, pakketten en scripts staan er alleen met `ACTIONS_SCRIPTS=on` (voor een VM ook
`ACTIONS_VM_SNIPPET`). Bij **Vanaf ISO** staan pakketten en scripts alleen als je automatisch installeren aanvinkt.

De monitor maakt van de pakketnamen zelf de opdracht. Die staat als script op de kaart, dus je typt de
machinenaam om te bevestigen.

| Systeem | Opdracht |
|---|---|
| Debian, Ubuntu | `apt-get` |
| Alpine | `apk` |
| Fedora, Rocky, Alma | `dnf` |
| Arch | `pacman` |

| Goed om te weten | |
|---|---|
| Tijdzone | Een nieuwe VM met een script (ook alleen door de toetsenbordkeuze) krijgt de tijdzone van de Proxmox-server. Een cloud-image staat anders op UTC. |
| Tijdslimiet | Een installatiescript krijgt 30 minuten. Een desktop installeren duurt op harde schijven al snel meer dan tien. |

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

Op de machine gebeurt het in deze volgorde:

1. je pakketten;
2. het toetsenbord (alleen Linux-VM);
3. je eigen script.

| Onderwerp | Regel |
|---|---|
| Starten | Een script vraagt **Meteen starten**: op een machine die uit staat kan niets draaien. |
| Mislukt script | **De machine blijft bestaan**, deels ingericht. De uitvoer staat op de kaart. Pas het script aan en verwijder de machine voor je opnieuw probeert. |
| Meer machines | Na een mislukt script begint er geen nieuwe. |
| Geen script | Een kopie van een sjabloon en een ISO die je met de hand doorloopt, krijgen er geen. |

### Een vast adres geven

1. Kies bij **Adres** voor **Vast adres**.
2. Vul de velden in:

| Veld | Voorbeeld | Uitleg |
|---|---|---|
| IP-adres (bij meerdere: eerste adres) | `192.168.0.50/24` | Met de grootte van het netwerk erachter. `/24` = adressen van `.1` tot `.254`. |
| Gateway | `192.168.0.1` | Het adres van de router, in hetzelfde netwerk. |
| DNS-server | leeg | Leeg = dezelfde als de Proxmox-server. |

Bij meerdere machines telt de monitor door: 3 machines vanaf `.50` krijgen `.50`, `.51` en `.52`.

> **Kies adressen buiten het DHCP-bereik van je router.** Deelt de router `.100` tot `.200` uit, neem dan
> bijvoorbeeld `.50`. Anders kan de router hetzelfde adres later aan een ander toestel geven. De monitor kan dat
> bereik niet zien.

```mermaid
flowchart LR
    A[".1<br/>router"] --- B[".2 tot .99<br/>vrij voor vaste adressen"] --- C[".100 tot .200<br/>DHCP van de router"]
```

De monitor weigert een adres dat de Proxmox-server zelf heeft, of dat vast staat ingesteld bij een machine die zijn
token mag bekijken. Andere toestellen en machines met DHCP ziet hij niet.

| Machine | Zo komt het adres erop |
|---|---|
| Container | In de netwerkkaart, door Proxmox. |
| Linux-VM uit een cloud-image | Via cloud-init bij de eerste start. |
| Kopie van een sjabloon | Een container altijd; een VM alleen als het sjabloon een cloud-init-schijf heeft. |
| Automatisch installeren | Het geïnstalleerde systeem krijgt het adres. **Tijdens** het installeren is nog DHCP nodig. Zonder DNS-server geldt die van de Proxmox-server. |
| Zelf installeren vanaf een ISO | Niet in het formulier: vul het in het installatieprogramma in. |

<details>
<summary>Vast adres via een workflow, de assistent of een agent</summary>

| Weg | Hoe |
|---|---|
| Workflow | Geef `fixedAddress` mee aan de [voorstel-API](n8n.md). |
| Assistent of MCP | Zeg het adres en de gateway erbij. Een AI-model kiest zelf nooit een adres. |
| Locatie met een agent | Werk ook de agent bij; anders staat er *adres via DHCP* op de kaart. |

Het adres van een **bestaande** machine wijzigen kan niet.

</details>

## Voorinstellingen

Een voorinstelling is een ingevuld formulier met een naam, bijvoorbeeld *Webserver voor de les*.

| Actie | Hoe |
|---|---|
| Bewaren | Vul het formulier in, klik op **Deze instellingen bewaren**, typ een naam en klik **Bewaar**. Dezelfde naam vervangt de oude. |
| Gebruiken | Kies ze in de lijst, pas aan wat nodig is en klik **Voorstel maken**. |
| Verwijderen | Kies ze en klik **Verwijder voorinstelling**. |

Voorinstellingen staan op de server, dus elke beheerder ziet dezelfde. Er staat nooit een wachtwoord in. Zet ook
geen wachtwoord in een eigen script, want dat wordt mee bewaard.

## Een eigen sjabloon (mag, hoeft niet)

1. Maak een VM of container zoals de kopieën moeten beginnen.
2. Zet hem in de pool `ai` en geef hem de tag `ai-template`.
3. Kies in Proxmox **Convert to template**.

| Goed om te weten | |
|---|---|
| Wachtwoorden | Alle kopieën hebben **dezelfde** als het sjabloon. |
| Momentopnames | Proxmox maakt geen sjabloon van een machine die er heeft: verwijder ze eerst onder **Snapshots**. |

## Nieuwe VM's uit een cloud-image (mag, hoeft niet)

Een **cloud-image** is een schijf waarop Linux al geïnstalleerd is. Bij de eerste start stelt **cloud-init** de
naam, de gebruiker, het wachtwoord en het netwerk in. Er valt niets te installeren. Proxmox 8.4 of nieuwer is
nodig.

**1. Opslag openzetten.** Ga naar **Datacenter → Storage → local → Edit** en vink bij Content ook **Import** en
**Snippets** aan.

**2. Beeld ophalen**, in de shell van de node:

```sh
mkdir -p /var/lib/vz/import /var/lib/vz/snippets
wget -O /var/lib/vz/import/debian-13-generic-amd64.qcow2 \
  https://cloud.debian.org/images/cloud/trixie/latest/debian-13-generic-amd64.qcow2
```

**3. Het bestandje voor de guest agent maken:**

```sh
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
```

**4. Rechten toevoegen.** In Proxmox 8 heet `VM.GuestAgent.Audit` nog `VM.Monitor`.

```sh
pveum role modify AiMachines --append 1 --privs "VM.Config.Cloudinit VM.Config.CDROM \
  VM.Config.HWType VM.GuestAgent.Audit"
```

**5. De monitor instellen** in `server/.env`, en daarna herstarten:

```ini
ACTIONS_VM_SNIPPET=local:snippets/monitor-agent.yaml
# Alleen als de beelden niet op de opslag local staan.
ACTIONS_IMAGE_STORAGE=
```

| Goed om te weten | |
|---|---|
| Zonder `ACTIONS_VM_SNIPPET` | VM's worden wel aangemaakt, maar zonder guest agent. Er kan dan geen script in draaien. |
| Internet | Het bestandje installeert de agent van het internet, dus de VM moet bij de eerste start naar buiten kunnen. |
| Toetsenbord | Zonder de regels `keyboard` staat de console op **qwerty**, en komen met een azerty-toetsenbord andere letters aan, ook in het wachtwoord. |
| Bestaande VM's | Het bestandje geldt alleen voor VM's die je daarna aanmaakt. |

**Gebruiken:** vraag bijvoorbeeld "Maak 2 Debian-VM's met nginx, namen web". Bij het goedkeuren kies je een
gebruikersnaam en een wachtwoord.

| Account op een cloud-image | |
|---|---|
| Gebruikersnaam | Niet `root`: die kan op een cloud-image niet inloggen. |
| Rechten | De gebruiker mag `sudo` zonder wachtwoord. |
| Script | Draait als root via die gebruiker, met een sleutel die alleen voor die VM gemaakt en daarna verwijderd wordt. |
| Inloggen | In Proxmox via **Console**. |

## Zelf installeren vanaf een ISO

Voor wie het installatieprogramma zelf wil doorlopen, met alle stappen.

1. Zet in Proxmox een ISO klaar: **local** → **ISO Images** → **Download from URL** of **Upload**. Voor Debian is de
   "netinst"-ISO van debian.org genoeg.
2. Kies in het formulier **Vanaf ISO**, de ISO, het aantal en een naam.
3. Vink **Automatisch installeren** uit (bij een ISO die de monitor kent staat het aan) en keur de kaart goed.
4. Elke VM start met een lege schijf vanaf de ISO. Klik op de kaart op **Console van ... openen**.
5. Loop het installatieprogramma door. Gebruikersnaam en wachtwoord kies je daar, per VM.

| Goed om te weten | |
|---|---|
| Console | Die van Proxmox zelf: meld je daar aan met een account dat de console van de VM mag openen. |
| Bereikbaar | Het adres van Proxmox moet vanaf je toestel bereikbaar zijn (thuis, of via een VPN). |
| Systemen | Gemaakt voor Linux. Windows vraagt andere virtuele hardware (virtio-stuurprogramma's, voor Windows 11 ook EFI en TPM) en werkt zo niet zonder meer. |

## Automatisch installeren

Dezelfde installatie van nul, maar zonder te klikken, voor meerdere VM's na elkaar of een paar tegelijk. Bij een
ISO die de monitor kent, staat dit **standaard aan**.

### Eenmalig klaarzetten

**1. Een ISO** onder **local → ISO Images** (of je eigen ISO-opslag):

| Systeem | Bestandsnaam bevat | Antwoorden | Pakketten tijdens de installatie |
|---|---|---|---|
| Ubuntu Server | `ubuntu` en `live-server` | autoinstall | van de ISO, de guest agent van het internet |
| Debian | `debian` en `netinst` | preseed | van `deb.debian.org`: de VM moet op het internet kunnen |
| Fedora Server | `fedora`, `server` en `netinst` of `dvd` | kickstart | netinst: van het internet; dvd: van de ISO. De guest agent van het internet |
| Rocky Linux, AlmaLinux | `rocky` of `almalinux`, de versie, en `minimal` of `dvd` | kickstart | van de ISO, de guest agent van het internet |

Voor een andere ISO, of een nieuwere versie die iets anders vraagt, maak je [een eigen installer](installers.md).

**2. De rechten voor de rol**, in de shell van de node:

```sh
pveum role modify AiMachines --append 1 --privs "VM.Config.CDROM VM.Config.HWType \
  VM.GuestAgent.Audit VM.Console"
```

**3. Het adres**, in `server/.env`:

```ini
INSTALL_URL=http://<adres-van-de-monitor>:8099
```

**4. De poort openzetten:** zet `:docker-compose.install.yml` achteraan `COMPOSE_FILE` in `.env`, en voer daarna uit:

```sh
docker compose up -d
```

### Gebruiken

1. Kies **Vanaf ISO** en de ISO. **Automatisch installeren** staat aan.
2. Kies het toetsenbord en klik op **Voorstel maken**.
3. Kies op de kaart het account: zelf een naam en wachtwoord, of
   [een account per machine](opdrachten.md#een-account-per-machine-bijvoorbeeld-per-gebruiker) met een lijst om te
   downloaden.
4. Blijf in de console van het toetsenbord af terwijl de monitor typt.

Elke VM krijgt:

| Instelling | Waarde |
|---|---|
| Taal | Engels |
| Toetsenbord | het gekozen toetsenbord |
| Tijdzone | die van de Proxmox-server |
| Schijf | de hele eerste schijf (`/dev/sda`) |
| Software | OpenSSH en de guest agent, geen grafisch bureaublad |
| Account | de gebruiker mag `sudo`; `root` krijgt geen wachtwoord |

| Goed om te weten | Uitleg |
|---|---|
| Rocky en AlmaLinux 10 | Vragen een processor van niveau x86-64-v3. De monitor zet de VM op dat type; op een oudere server start ze niet. Neem daar versie 9. |
| Duur | Ongeveer een kwartier per VM, op harde schijven langer. |
| Schatting | Na een geslaagde installatie onthoudt de monitor de duur. De kaart schat de volgende keer met de laatste vijf met dezelfde installer en opslag. |
| Tegelijk | Stel je in bij de [grenzen](opdrachten.md#grenzen-en-controle-op-ruimte). |
| Herstarten | Herstart de monitor in die tijd liever niet. |
| VM verwijderd of gestopt | De monitor merkt het na ongeveer een halve minuut. De kaart zegt wat er gebeurde en de volgende machines worden niet meer gemaakt. |

Een Linux-VM uit een cloud-image met een script wordt op dezelfde manier bewaakt.

### Pakketten en een script erbij

Met `ACTIONS_SCRIPTS=on` bouw je zo een oefenomgeving vanaf nul.

1. De installer zet een tijdelijke sleutel van de monitor bij `root`.
2. Na de herstart logt de monitor daarmee in via SSH.
3. Hij voert het script als root uit en haalt de sleutel weer weg.

De monitor moet de VM dus via SSH (poort 22) kunnen bereiken. Mislukt het script, dan is het systeem wel
geïnstalleerd en staat de uitvoer op de kaart.

### Zo werkt het: opstarten van de ISO, niet via PXE

De monitor gebruikt **geen PXE-boot**. Je verandert niets aan je DHCP-server en er is geen TFTP-server nodig.

| | Zoals de monitor het doet | PXE-boot |
|---|---|---|
| Waar start de VM van | de ISO in Proxmox | het netwerk |
| Wat moet er in je netwerk | niets extra, gewoon DHCP | DHCP-instellingen en een TFTP-server |
| Hoe weet de installer wat hij moet doen | ingetypt in het opstartmenu | in het bestand van de PXE-server |

<details>
<summary>De stappen achter de schermen, en wat er open staat</summary>

1. De VM start van de ISO in Proxmox, zoals bij een installatie met de hand.
2. In het opstartmenu typt de monitor een paar regels, via de toetsaanslagen van Proxmox (`sendkey`). Daarin staat
   het adres van het antwoordbestand.
3. De installer haalt dat bestand over http bij de monitor (poort 8099): naam, gebruiker, netwerk, toetsenbord.
4. Hij installeert zichzelf en herstart. De guest agent meldt daarna het adres.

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

Poort 8099 geeft alleen de antwoorden van de installatie die nu loopt, onder een geheim adres, over gewoon http.
Daarin staan de gebruikersnaam en een versleutelde vorm (hash) van het wachtwoord, niet het wachtwoord zelf.

</details>

> Gebruik automatisch installeren alleen binnen een eigen netwerk en zet poort 8099 nooit open naar het internet.

## De AI laten installeren (experimenteel)

Voor een ISO zonder antwoordbestand, zoals Ubuntu Desktop. Een AI kijkt naar het scherm van de nieuwe VM en bedient
muis en toetsenbord.

1. Zet in `server/.env` `ACTIONS_SCREEN_MODEL` op een **model met vision** (een model dat beelden kan lezen). Het
   draait op de AI-server van de assistent.
2. Kies bij **Nieuw → Vanaf ISO** de ISO en vink **De AI installeert** aan. Dat vinkje staat er alleen bij een ISO
   zonder automatische installatie.
3. Kies of je een **grafisch bureaublad** en een **SSH-server** wilt, en geef eventueel **extra aanwijzingen**.
4. Keur goed en typ de gebruikersnaam en het wachtwoord.
5. Kijk mee in de console van Proxmox, zonder te typen.

Voor elke installatie toont de monitor het model een proefbeeld. Wijst het de verkeerde plaats aan, dan wordt er
niets gemaakt.

| Goed om te weten | |
|---|---|
| Duur | Al snel 20 tot 60 minuten. Na 90 minuten of 250 stappen stopt de AI. |
| Aanwijzingen | Gelden alleen tijdens het installeren. |
| Privacy | De schermbeelden van die ene VM gaan naar je AI-server. |
| Stoppen | Zet de VM uit in Proxmox; de AI houdt dan op. |
| Mislukt | De VM blijft staan: neem het over in de console of verwijder ze. |
| Niet mogelijk | Meer dan 1 VM per voorstel, een vast adres, locaties met een agent. |

> **Wachtwoord:** de monitor typt het zelf, de AI krijgt de tekst niet. Klikt de AI in een verkeerd veld of op
> "wachtwoord tonen", dan staat het wel leesbaar op een schermbeeld. Kies daarom een tijdelijk wachtwoord en
> verander het na de installatie.

### Pakketten, een eigen script en SSH

**Nodig:** `ACTIONS_SCRIPTS=on` en `INSTALL_URL` (dezelfde als bij automatisch installeren). De velden zijn die van
de andere manieren.

1. Na het herstarten meldt de AI zich aan en opent een terminal.
2. De monitor kijkt met een aparte vraag of er echt een terminal voor staat.
3. Daar typt hij **één regel** die het script ophaalt en met `sudo` uitvoert. De AI noemt alleen de plaats en kent
   de regel niet.

Zonder terminal typt de monitor niets, ook het wachtwoord van `sudo` niet, zodat de regel niet in een browser of
zoekveld belandt. Het blijft het oordeel van een AI, geen garantie.

| Onderwerp | Uitleg |
|---|---|
| Controle | Het script staat op de kaart, de reviewer controleert het en je typt de naam ter bevestiging. |
| Resultaat | De VM meldt zelf **gelukt of mislukt**. De uitvoer blijft in de VM, in `/var/log/monitor-script.log`. |
| SSH-server | Bij Debian aangevinkt in het installatieprogramma, bij andere systemen door het script. |
| Netwerk | De VM moet `INSTALL_URL` en de pakketbronnen kunnen bereiken. |

**Geprobeerd**, telkens één keer:

| Wat | Resultaat |
|---|---|
| Ubuntu Desktop met SSH-server en script, via de monitor | gelukt op 29 december 2026 |
| Debian | alleen als proefscript |
| De controle op een terminal | kwam er daarna bij, nog niet op een echte server geprobeerd |
| Windows en andere systemen | niet geprobeerd |

<details>
<summary>Eigen opdrachten per systeem</summary>

Zet een `.toml`-bestand in `installers/screen/` (in Docker gemount door `docker-compose.install.yml`):

```toml
label = "Linux Mint"
match = ["linuxmint"]          # woorden die in de bestandsnaam van de ISO staan
always_desktop = true          # kent alleen een versie met bureaublad
instructions = """
Install Linux Mint. Erase the disk. You are done at the login screen.
"""
```

</details>

## Een machine meteen laten inrichten (scripts)

Een script draait na het aanmaken als `root`: software installeren, instellingen zetten, of een opgave met een fout
erin klaarzetten.

**Aanzetten** (standaard uit), in `server/.env`:

```ini
ACTIONS_SCRIPTS=on
```

| Wie | Kan een script meegeven aan |
|---|---|
| De AI | nieuwe containers en VM's uit een cloud-image |
| Het formulier | die twee, en een automatische installatie |

| Onderwerp | Uitleg |
|---|---|
| Op de kaart | Het **hele script**, exact wat er draait. **Lees het**: de uitleg van de AI kan afwijken van wat het script doet. |
| Bevestigen | Je typt de naam van de eerste machine. |
| Meer machines | Eén voor één, of zoveel tegelijk als bij de [grenzen](opdrachten.md#grenzen-en-controle-op-ruimte) staat. Stopt een script met een fout, dan begint er geen nieuwe. |
| Uitvoer | Zie alleen jij. De AI krijgt ze niet, want er kunnen wachtwoorden in staan. |
| Bewaren | Het script en de laatste 4000 tekens uitvoer blijven bij het voorstel. |

> Een script kan alles binnen die machine, ook het netwerk op waar ze in zit. Zet proefmachines liefst op een eigen
> VLAN.

## Oefeningen met bewuste fouten (voor opleidingen)

Een oefening waarin cursisten fouten moeten zoeken, bevat die fouten met opzet. De controle-AI zou ze afkeuren.

1. Zet eenmalig in `server/.env` `ACTIONS_EXERCISES=on` (samen met `ACTIONS_SCRIPTS=on`) en herstart de monitor.
   Zonder deze regel is er in het formulier niets van te zien.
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
