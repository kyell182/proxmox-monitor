# Rechten in Proxmox

Het script [`host/proxmox-rights.sh`](../host/proxmox-rights.sh) maakt in Proxmox alles aan wat de monitor nodig
heeft: gebruikers, tokens, rollen, de pool en de rechten. Dezelfde stappen staan [met de hand](#met-de-hand)
verderop.

## Twee gebruikers, met een reden

```mermaid
flowchart LR
    subgraph P["Proxmox"]
        R["monitor@pve<br/>token web"] -->|"PVEAuditor op /<br/>alleen lezen"| A["alles bekijken"]
        W["ai-actions@pve<br/>token monitor"] -->|"rol AiMachines"| B["alleen de pool ai"]
    end
    M["Monitor"] -- "altijd" --> R
    M -- "na een klik op Goedkeuren" --> W
```

Het token dat de hele tijd in gebruik is, kan niets veranderen. Het token dat wel iets kan, reikt niet verder dan
de pool `ai` en wat je er zelf bij geeft, en wordt pas gebruikt nadat een beheerder een voorstel goedkeurt.

## Met het script

Kies eerst wat de monitor mag:

| Keuze | Wat er gemaakt wordt |
|---|---|
| `lezen` | alleen `monitor@pve` met een token dat kan lezen |
| `alles` | dat, en de pool, de rol en het token voor AI-opdrachten |

**Vanaf de machine waarop de monitor draait** (of een andere Linux- of Mac-computer met deze map), in de map van de
monitor. PowerShell kent de `<` niet; gebruik daar de tweede manier.

```sh
ssh root@<proxmox> sh -s -- alles < host/proxmox-rights.sh
```

**Of in de shell van de Proxmox-server zelf** (in de webinterface: de node → **Shell**): maak een bestand met
`nano proxmox-rights.sh`, plak de inhoud van het script erin, bewaar en voer uit:

```sh
sh proxmox-rights.sh alles
```

Lees een script voor je het als root uitvoert. Dit script voegt alleen toe en verwijdert niets, dus opnieuw
uitvoeren mag.

## Aanpassen aan je situatie

Elke Proxmox is anders. Niets aan het script hoef je te wijzigen: zet voor het commando wat bij jou anders is.

Kijk eerst wat er zou gebeuren. Met `DRY=ja` toont het script elke opdracht en voert het niets uit:

```sh
ssh root@<proxmox> DRY=ja sh -s -- alles < host/proxmox-rights.sh
```

In de shell van Proxmox zelf is dat `DRY=ja sh proxmox-rights.sh alles`.

| Naam | Standaard | Waarvoor |
|---|---|---|
| `STORAGE` | `local-lvm` | opslag voor schijven van nieuwe machines; meer dan een mag |
| `TEMPLATE_STORAGE` | `local` | opslag met sjablonen, ISO's en cloud-images; meer dan een mag |
| `BACKUP_STORAGE` | leeg | opslag voor back-ups; leeg is geen back-ups laten starten |
| `NETWORK` | `/sdn/zones/localnetwork` | welke netwerken gebruikt mogen worden; een brug: `/sdn/zones/localnetwork/vmbr1` |
| `POOL` | `ai` | de pool waarin de AI mag werken (`ACTIONS_POOL`) |
| `MANAGE` | leeg | nummers van bestaande machines die de AI mag beheren |
| `INSTALL` | `ja` | `nee` laat de rechten voor cloud-images, ISO's en de console weg |
| `READER`, `READER_TOKEN` | `monitor@pve`, `web` | gebruiker en token om mee te kijken |
| `ACTOR`, `ACTIONS_TOKEN` | `ai-actions@pve`, `monitor` | gebruiker en token voor AI-opdrachten; op een [agentlocatie](agent.md) is het token `agent` |
| `ROLE`, `OPERATE_ROLE` | `AiMachines`, `AiOperate` | namen van de rollen |
| `BASE_PRIVS`, `INSTALL_PRIVS`, `OPERATE_PRIVS` | zie het script | de rechten in de rollen zelf |

Voorbeelden, in de shell van Proxmox. Neem alleen het commando dat bij je past.

Twee opslagen voor schijven, en back-ups op de NAS:

```sh
STORAGE="local-lvm ssd" BACKUP_STORAGE=nas-backup sh proxmox-rights.sh alles
```

Alleen containers en sjablonen, niets om te installeren, en alleen op brug vmbr1:

```sh
INSTALL=nee NETWORK=/sdn/zones/localnetwork/vmbr1 sh proxmox-rights.sh alles
```

Twee bestaande machines erbij:

```sh
MANAGE="103 105" sh proxmox-rights.sh alles
```

Je had al een eigen gebruiker en token om mee te kijken:

```sh
READER=kijker@pve READER_TOKEN=scherm sh proxmox-rights.sh lezen
```

Over `ssh` krijgt een waarde met spaties twee paar aanhalingstekens:
`ssh root@<proxmox> 'STORAGE="local-lvm ssd"' sh -s -- alles < host/proxmox-rights.sh`.

Welke opslag er is, toont `pvesm status`. Bestaat een opgegeven opslag niet, dan stopt het script voor het iets
maakt. Gebruik je andere namen, zet dezelfde dan ook in `server/.env` (`ACTIONS_POOL`, `ACTIONS_STORAGE`,
`ACTIONS_BACKUP_STORAGE`, `ACTIONS_TOKEN_ID`).

Een rol die al bestaat krijgt rechten **erbij**; het script haalt er nooit een weg. Krapper maken doe je onder
**Datacenter → Permissions → Roles**.

## Daarna

Het script toont per token een tabel met het **geheim** (`value`). Proxmox toont dat maar één keer. Onderaan
staat het certificaat van Proxmox.

| Wat | Waar invullen |
|---|---|
| `monitor@pve!web` en het geheim | **Instellingen → Verbindingen → Verbinding toevoegen** |
| `ai-actions@pve!monitor` en het geheim | `ACTIONS_TOKEN_ID` en `ACTIONS_TOKEN_SECRET` in `server/.env` |
| Het certificaat | bij de verbinding, en als bestand in `server/certs/` voor AI-opdrachten |

Zet een geheim nooit in git of in een chat. Is het verloren, verwijder dan het token onder **Datacenter →
Permissions → API Tokens** en voer het script opnieuw uit: het maakt een nieuw token.

## Met de hand

Hetzelfde als `alles`, zonder het script. Het token om mee te kijken maak je in
[installatie.md](installatie.md#6-in-proxmox-een-token-maken-dat-alleen-kan-lezen).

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

Voor nieuwe containers is ook een besturingssysteem nodig op die opslag. In de webinterface van Proxmox:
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

### Een bestaande installatie bijwerken

Zijn de rollen al eerder gemaakt, dan krijgen ze de nieuwe rechten zo (de tweede regel alleen als `AiOperate`
bestaat):

```sh
pveum role modify AiMachines --privs "VM.Snapshot VM.Backup" --append
pveum role modify AiOperate --privs "VM.Config.Disk VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup" --append
```

## Wat elk recht doet

| Recht | Waarvoor |
|---|---|
| `VM.Allocate` | nieuwe machines maken, en eigen machines weer verwijderen |
| `VM.Clone` | een sjabloon kopiëren |
| `VM.Audit`, `Pool.Audit` | de machines in de pool zien |
| `VM.PowerMgmt` | aan en uit, en scripts |
| `VM.Config.CPU`, `VM.Config.Memory` | processors en geheugen |
| `VM.Config.Disk` | schijven, ook groter maken |
| `VM.Config.Network` | netwerkkaart en VLAN |
| `VM.Config.Options` | tags |
| `VM.Snapshot`, `VM.Backup` | momentopnames en back-ups |
| `VM.Config.Cloudinit`, `VM.Config.CDROM`, `VM.Config.HWType` | VM's uit een cloud-image of vanaf een ISO |
| `VM.Console` | toetsen en scherm bij automatisch installeren en bij de installerende AI |
| `VM.GuestAgent.Audit` (Proxmox 8: `VM.Monitor`) | het adres van een nieuwe VM opvragen |
| `PVEDatastoreUser` op een opslag | daar ruimte gebruiken |
| `PVESDNUser` op `localnetwork` | een machine op een brug aansluiten |
| `PVEAuditor` op `/nodes` | waarschuwen als een server te weinig geheugen vrij heeft (alleen lezen) |

Zonder aanpassing krijgt de rol `AiMachines` alles wat hierboven staat, ook voor functies die nog niet aanstaan.
Krapper kan met `INSTALL=nee` of een eigen `BASE_PRIVS`. Een recht in Proxmox zet ook niets aan in de monitor: scripts, automatisch installeren en de installerende AI hebben elk hun
eigen instelling.

## Wat het script niet doet

- **Machines in de pool zetten:** **Datacenter → ai → Members → Add**.
- **Cloud-images voorbereiden:** bij de opslag **Import** en **Snippets** aanvinken en het beeld ophalen
  ([stappen](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet)).
- **Iets op de monitor instellen:** `server/.env` vul je zelf in.

## Nakijken en intrekken

Wat de gebruiker voor AI-opdrachten mag:

```sh
pveum user permissions ai-actions@pve
```

AI-opdrachten in Proxmox weer onmogelijk maken (meekijken blijft werken):

```sh
pveum user token remove ai-actions@pve monitor
```

Eén bestaande machine weer weghalen:

```sh
pveum acl delete /vms/103 --users ai-actions@pve --roles AiOperate
```
