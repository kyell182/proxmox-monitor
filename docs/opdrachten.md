# AI-opdrachten met goedkeuring

Vraag een AI om iets klaar te zetten, in de assistent van de webpagina ([assistent.md](assistent.md)) of via
MCP ([mcp.md](mcp.md)). De AI doet een **voorstel**. Er gebeurt pas iets als een beheerder in de webpagina op
**Goedkeuren en aanmaken** klikt.

Voorbeelden:

- "Maak 3 containers met Debian 13, 2 GB geheugen en 16 GB schijf, namen web."
- "Zet 12 keer het sjabloon linux-basis klaar voor de les van morgen."
- "Een testserver op VLAN 30, nog niet starten."

> Nog maar weinig getest op een echte Proxmox. Probeer het eerst met één kleine machine.

## Wat de AI kan voorstellen

| Voorstel | Wat de AI mag kiezen |
|---|---|
| Nieuwe containers | besturingssysteem, aantal, naam, geheugen, processors, schijf, VLAN, starten |
| Kopieën van een sjabloon (VM of container) | sjabloon, aantal, naam, geheugen, processors, starten |

Grenzen: hoogstens 20 machines per keer, 128 tot 8192 MB geheugen, 4 processors en 64 GB schijf per machine.
De opslag en de netwerkbrug komen uit de instellingen, niet van de AI.

## Wat vaststaat

- Een AI kan alleen voorstellen. Een gereedschap om goed te keuren of uit te voeren bestaat niet, welk merk of
  model er ook gekoppeld is.
- Goedkeuren kan alleen een ingelogde beheerder, met de knop. Zonder login staat de functie uit.
- Uitgevoerd wordt precies wat in het voorstel staat, één keer, binnen 10 minuten.
- Nieuwe containers zijn altijd **unprivileged**, zonder koppelingen met de server. `nesting` staat aan, zoals
  Proxmox zelf standaard doet; nieuwere systemen zoals Debian 13 hebben dat nodig.
- Het wachtwoord voor `root` typt de beheerder bij het goedkeuren. De AI ziet het niet en de monitor bewaart
  het niet.
- Er wordt niets verwijderd en niets aan bestaande machines veranderd.
- De voorstellen blijven bewaard, met wie ze goedkeurde.

Een AI die zelf een token of wachtwoord van Proxmox heeft, of via SSH op een server werkt, gaat buiten de
monitor om. Geef een AI dat niet.

## 1. In Proxmox

In de shell van een node. Vervang `local-lvm` door de opslag voor de nieuwe machines, `local` door de opslag
met de besturingssystemen en `vmbr0` door de netwerkbrug.

```sh
pveum pool add ai
pveum role add AiMachines --privs "VM.Allocate VM.Clone VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory VM.Config.Disk VM.Config.Network VM.Config.Options Pool.Audit"
pveum user add ai-actions@pve
pveum acl modify /pool/ai --users ai-actions@pve --roles AiMachines
pveum acl modify /storage/local-lvm --users ai-actions@pve --roles PVEDatastoreUser
pveum acl modify /storage/local --users ai-actions@pve --roles PVEDatastoreUser
pveum acl modify /sdn/zones/localnetwork --users ai-actions@pve --roles PVESDNUser
pveum acl modify /nodes --users ai-actions@pve --roles PVEAuditor
pveum user token add ai-actions@pve monitor --privsep 0
```

De laatste opdracht toont het geheim van het token **één keer**.

Dit token kan alleen machines in de pool `ai` aanmaken en beheren. Het token waarmee de monitor uitleest
blijft alleen-lezen. De laatste regel met `/nodes` is alleen lezen: daarmee staat bij een voorstel een
waarschuwing als de server te weinig geheugen vrij heeft.

Voor nieuwe containers is een besturingssysteem nodig op die opslag. In de webinterface van Proxmox:
de opslag `local` → **CT Templates** → **Templates**.

## 2. Een eigen sjabloon (mag, hoeft niet)

Maak een VM of container zoals de kopieën moeten beginnen, zet hem in de pool `ai`, geef hem de tag
`ai-template` en kies **Convert to template**.

Alle kopieën hebben **dezelfde wachtwoorden** als het sjabloon.

## 3. In de monitor

In `server/.env`, daarna de monitor opnieuw starten:

```
ACTIONS_TOKEN_ID=ai-actions@pve!monitor
ACTIONS_TOKEN_SECRET=het-geheim
ACTIONS_POOL=ai
ACTIONS_STORAGE=local-lvm
ACTIONS_TEMPLATE_STORAGE=local
ACTIONS_BRIDGE=vmbr0
```

Het adres en het certificaat komen van `PROXMOX_URL` en `PROXMOX_CA_FILE`. Staan die er niet, vul dan
`ACTIONS_PROXMOX_URL` (en zo nodig `ACTIONS_CA_FILE`) in. De login moet aan staan; voor MCP ook `READ_KEY`.

## Gebruiken

1. Vraag de AI wat er beschikbaar is, en daarna om de machines.
2. Open in de webpagina **Voorstellen** en controleer elke regel.
3. Typ bij nieuwe containers een wachtwoord van minstens 8 tekens.
4. Klik op **Goedkeuren en aanmaken** of **Afwijzen**. Per machine staat erbij of het gelukt is, met de
   waarschuwingen van Proxmox. Na een fout stopt de reeks.

## Nog niet mogelijk

- Iets configureren binnenin de machine.
- Nieuwe VM's vanaf nul (een kopie van een VM-sjabloon kan wel).
- Bestaande machines starten, stoppen of aanpassen.
- Opruimen: dat gebeurt met de hand in Proxmox.
- Locaties die via een agent gekoppeld zijn. Voorstellen werken op één Proxmox die de monitor rechtstreeks bereikt.
