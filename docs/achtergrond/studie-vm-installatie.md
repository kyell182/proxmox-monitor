# Studie: VM's laten aanmaken en installeren door een AI

**Status (29 december 2026):** gebouwd zijn A (cloud-images), B (ISO met de console) en het automatisch installeren
van Ubuntu Server, Debian (netinst), Fedora Server, Rocky en AlmaLinux (alle op een echte Proxmox beproefd). D (een AI die het scherm bedient) is niet gebouwd. Gebruik:
[machines.md](../machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet). De tekst hieronder is de studie zoals
ze de keuzes onderbouwde.

**De vraag:** kan de monitor ook VM's aanmaken en volledig installeren, ook in reeks, zoals nu met containers?

**Kort antwoord:** ja. Voor Linux is de beste weg een **cloud-image met cloud-init**: daar valt niets te
installeren of aan te klikken. Een installatie vanaf een ISO kan ook, met minder zekerheid.

## Containers en VM's: het verschil

| | Container | VM |
|---|---|---|
| Wat is het | een afgeschermd deel van de server, met de kernel van de server | een volledige virtuele computer met eigen kernel |
| Nieuw maken | uit een kant-en-klaar sjabloon van Proxmox | leeg: er moet nog een besturingssysteem op |
| Van buitenaf instellen | rechtstreeks via Proxmox | alleen via cloud-init of een programma in de VM (guest agent) |
| Nu in de monitor | aanmaken, gebruiker, script, verwijderen | hetzelfde bij cloud-images; ook vanaf een ISO |

## Vier manieren

| Manier | Werkt met | Volledig automatisch | Betrouwbaar | Vooraf te controleren |
|---|---|---|---|---|
| **A. Cloud-image met cloud-init** | Debian, Ubuntu en andere Linux | ja | hoog | ja |
| **B. ISO, zelf installeren in de console** | elke ISO, ook Windows | nee | hoog | ja |
| **C. ISO met vaste toetsaanslagen** | systemen waarvoor het rijtje gemaakt is | ja | redelijk, breekt bij een nieuw installatiemenu | ja |
| **D. ISO, een AI kijkt en klikt via VNC** | in principe elke ISO | ja | onbekend, eerst een proef | nee |

Volgorde van bouwen: **A**, dan **B**, dan een proef met **D**. C is alleen de moeite voor een ISO die heel vaak
terugkomt.

## Wat is cloud-init

Een programma in Linux dat bij de **eerste start** instellingen ophaalt en toepast. Proxmox geeft ze mee op een
klein virtueel schijfje. Een **cloud-image** is een schijf waarop Linux al geïnstalleerd is, met cloud-init erop.
Debian en Ubuntu bieden die zelf aan.

```mermaid
flowchart LR
    I[Eén cloud-image] --> A[VM web-01]
    I --> B[VM web-02]
    P[Instellingen uit Proxmox:<br>naam, gebruiker, wachtwoord, netwerk] --> A
    P --> B
```

Elke VM krijgt zo een eigen naam, een eigen machine-ID, eigen SSH-hostsleutels en een eigen IP-adres, terwijl
ze van hetzelfde beeld komen.

## B. Een ISO met de console

Gebouwd op 28 december 2026, via het formulier (**Vanaf ISO**, zie de
[handleiding](../machines.md#zelf-installeren-vanaf-een-iso)). De AI stelt dit soort VM nog niet voor.

Ook gebouwd: **Ubuntu Server dat zichzelf installeert** (autoinstall). De monitor typt drie regels in het
opstartmenu via Proxmox (recht `VM.Console`) en biedt de antwoorden aan op een eigen poort
([handleiding](../machines.md#automatisch-installeren)). Eerst beproefd op een echte Proxmox op 29 december
2026. Op dezelfde dag volgden Debian (preseed) en Fedora, Rocky en AlmaLinux (kickstart), ook beproefd. Elke
installer is nu een map, en je kunt er zelf bij zetten ([installers.md](../installers.md)). Een AI die
het scherm bedient, is niet gebouwd.

1. De beheerder kiest in het formulier een ISO die **al op de server staat**.
2. De tweede AI controleert, een beheerder keurt goed.
3. De monitor maakt de VM, hangt de ISO eraan en start ze.
4. De kaart krijgt een knop **Console openen** naar Proxmox. De beheerder logt daar in en installeert.

Voor Windows is dit, samen met een zelfgemaakt sjabloon om daarna te kopiëren, de praktische weg. Volledig
automatisch kan met een antwoordbestand (`autounattend.xml`) op een tweede schijfje; dat is een latere uitbreiding.

## D. Een AI die kijkt en klikt

```mermaid
flowchart LR
    A[Beheerder keurt de installatie goed] --> B[Monitor maakt een lege VM met de ISO]
    B --> C[Schermafbeelding via VNC]
    C --> D[AI met beeldherkenning kiest de volgende stap]
    D --> E[Monitor typt]
    E --> C
    D -->|klaar| F[Controle en rapport]
```

**Grenzen die erbij horen**

| Grens | Regel |
|---|---|
| Toegang | Alleen de nieuwe, lege VM. Geen toegang tot andere machines. |
| Wachtwoord | Het wachtwoord typt de beheerder bij het goedkeuren. Vraagt het installatiescherm erom, dan typt de monitor het; de AI krijgt het niet. |
| Maximum en bewijs | Een maximum aantal stappen en minuten, een stopknop, en elke schermafbeelding bewaard. |
| Standaard | Standaard uit. |

**Eén verschil met de vaste regel van de app.** Nu keurt een beheerder precies goed wat er gebeurt. Hier keurt de
beheerder een **opdracht** goed, en beslist de AI binnen die VM zelf de handelingen. De tweede AI kan de opdracht
controleren, maar niet elke klik vooraf. Dit vraagt een bewuste keuze voor het gebouwd wordt.

**Eerst een proef**, los van de monitor: één Debian-ISO, één model met beeldherkenning. Geslaagd als het **vijf
keer na elkaar** zonder hulp een werkende VM oplevert. Daarvoor is nodig: een VNC-verbinding met Proxmox
(waarschijnlijk een nieuwe dependency) en het recht `VM.Console`.

## Vragenlijst

Wat de assistent nog niet weet, vraagt hij. De lijst staat **vast in de code**, zodat er geen vraag vergeten
wordt. Alles staat op de kaart voor het goedkeuren.

| Vraag | Als niets gezegd wordt |
|---|---|
| Besturingssysteem (beeld of ISO) | altijd kiezen |
| Aantal en naam | 1, naam altijd kiezen |
| Geheugen, processors, schijf | 2 GB, 2, 20 GB |
| Netwerk | geen VLAN, adres via DHCP |
| Taal en toetsenbord | Nederlands, Belgisch (azerty) |
| Gebruiker | altijd invullen |
| Wat erop moet | niets extra |

Wachtwoorden horen niet in het gesprek: die typt de beheerder op de kaart.

## VM's in reeks

| Manier | Meerdere VM's |
|---|---|
| Manier A | Elke VM komt rechtstreeks van het beeld. Tien VM's is tien keer kopiëren en starten. |
| Manier B of D | Installeer **één** VM, kijk ze na, maak er een sjabloon van en kopieer dat. Tien keer installeren duurt tien keer zo lang en kan tien keer anders mislopen. Op de VM moet voor het sjabloon `cloud-init` staan en het machine-ID gewist zijn, anders lijken de kopieën voor het netwerk op elkaar. |

De bestaande grenzen en de controle op ruimte gelden. Rekenvoorbeeld: 10 VM's van 2 GB en 20 GB vragen
**20 GB vrij geheugen** en **200 GB opslag**, en er moet daarna nog 10% vrij blijven.

Op een server met 64 GB geheugen waarvan 40 GB in gebruik is (24 GB vrij, 6,4 GB reserve) blijft er 17,6 GB over:
dat voorstel wordt geweigerd. Acht VM's (16 GB) kan wel.

## Plan voor stap A: cloud-images

### Zo gaat het dan

"Maak 3 Debian-VM's met nginx, namen web" → voorstel → controle door de tweede AI → de beheerder kiest
gebruikersnaam en wachtwoord en keurt goed → de monitor maakt, start en richt in.

### Wat de beheerder eenmalig klaarzet in Proxmox

Proxmox 8.4 of 9 is nodig (voor de inhoudssoort **Import**).

1. **Datacenter → Storage → local → Edit:** bij Content ook **Import** en **Snippets** aanvinken.
2. **local → Import → Download from URL:** het beeld ophalen, bijvoorbeeld
   `https://cloud.debian.org/images/cloud/trixie/latest/debian-13-generic-amd64.qcow2`.
3. Voor software in de VM: een klein bestand dat de guest agent installeert. Daarmee kan de monitor het IP-adres
   van de VM opvragen. In de shell van de node:

```sh
cat > /var/lib/vz/snippets/monitor-agent.yaml <<'EOF'
#cloud-config
packages:
  - qemu-guest-agent
runcmd:
  - systemctl start qemu-guest-agent
EOF
```

4. **Extra rechten** voor het token van de opdrachten:

| Recht | Waarvoor |
|---|---|
| `VM.Config.Cloudinit` | gebruiker, wachtwoord en netwerk meegeven |
| `VM.Config.CDROM`, `VM.Config.HWType` | het schijfje van cloud-init en de virtuele hardware |
| `VM.GuestAgent.Audit` | het IP-adres van de VM lezen (Proxmox 9; in 8 heet dit `VM.Monitor`) |

De rechten kunnen in één keer bij de bestaande rol:

```sh
pveum role modify AiMachines --append 1 --privs "VM.Config.Cloudinit VM.Config.CDROM \
  VM.Config.HWType VM.GuestAgent.Audit"
```

### Proef (geslaagd op 28 december 2026)

Op Proxmox 9.2.11 is met het token van de opdrachten één Debian 13-VM via de API aangemaakt uit het beeld,
met het snippet-bestand, vergroot naar 10 GB en gestart. Het IP-adres was **26 seconden** na het starten op te
vragen. De guest agent zit niet in het beeld, dus het bestand is toegepast.

Het token ziet snippet-bestanden niet in de lijst van de opslag, maar mag ze wel koppelen. De monitor kan dus
niet vooraf nakijken of het bestand bestaat: de naam komt uit de instellingen en een fout van Proxmox komt op de
kaart.

Daarna ook geslaagd: inloggen met een gekozen wachtwoord en een script uitvoeren.

### Wat er in de code verandert

| Waar | Wat |
|---|---|
| `server/actions/kinds/creating/vm.py` | nieuw soort voorstel: VM uit een beeld |
| `server/actions/cluster/proxmox_writer.py` | beelden opsommen, VM aanmaken, IP-adres lezen |
| `server/actions/guest/cloud_init.py` | gebruiker, sleutel en netwerk voor cloud-init |
| `server/actions/cluster/made_machines.py`, `kinds/adjusting/delete.py` | ook zelfgemaakte VM's herkennen en mogen verwijderen |
| `server/actions/ai_tools.py`, assistent, MCP, `/api/propose` | het nieuwe gereedschap `stel_vms_voor` |
| `server/shared/settings/actions.py` | opslag met beelden en de naam van het snippet |
| `web/src/proposals/` | kaart voor een VM; een gebruikersnaam is hier verplicht |
| `server/tests/actions/test_vms.py` | tests met een nagebootste Proxmox |
| `docs/`, `server/.env.example` | uitleg en instellingen |

De controle door de tweede AI geldt vanzelf, want elk voorstel gaat langs dezelfde ingang. Er is geen nieuwe
dependency nodig. Locaties met een agent vielen buiten stap A; intussen [kan het daar ook](../agent.md).

### Wat vaststaat

| Onderwerp | Regel |
|---|---|
| Beelden | De AI kiest alleen uit beelden die de beheerder heeft klaargezet. |
| Wachtwoord | Het wachtwoord typt de beheerder; geen van beide AI's krijgt het. |
| Scripts | Scripts in een VM volgen dezelfde regels als in een container: alleen met `ACTIONS_SCRIPTS=on`, volledig op de kaart, en de uitvoer gaat niet naar een AI. |
| Verwijderen | Verwijderen kan alleen bij VM's die de monitor zelf maakte en die uit staan. |

### Klaar als

| Proef | Geslaagd als |
|---|---|
| Aanmaken | Drie VM's in één voorstel aangemaakt worden en alle drie bereikbaar zijn met de gekozen gebruiker. |
| Script | Een script (nginx) op alle drie draait. |
| Verwijderen | De VM's daarna via de assistent weer verwijderd kunnen worden. |
