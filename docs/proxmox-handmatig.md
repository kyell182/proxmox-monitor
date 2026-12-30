# Rechten in Proxmox met de hand

Hetzelfde als het [script](proxmox-rechten.md) met `alles`, opdracht per opdracht.

## AI-opdrachten

Het token om mee te kijken maak je in
[installatie.md](installatie.md#6-in-proxmox-een-token-maken-dat-alleen-kan-lezen).

In de shell van een node. Vervang `local-lvm` door de opslag voor de nieuwe machines, `local` door de opslag
met de besturingssystemen en `vmbr0` door de netwerkbrug.

```sh
pveum pool add ai
pveum role add AiMachines --privs "VM.Allocate VM.Clone VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory \
VM.Config.Disk VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup \
Pool.Audit"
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

## Bestaande machines laten beheren (mag, hoeft niet)

Wat in de pool `ai` staat, kan de AI al voorstellen te beheren. Voor een andere machine kies je dat per stuk.
Maak eerst één keer de rol, zonder recht om te verwijderen:

```sh
pveum role add AiOperate --privs "VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory VM.Config.Disk \
VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup"
```

Laat weg wat de AI niet mag voorstellen; zie [wat elk recht doet](#wat-elk-recht-doet).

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

## Back-ups laten starten (mag, hoeft niet)

Kies de opslag voor de back-ups, bijvoorbeeld `nas-backup`, geef het token daar recht op en zet hem in
`server/.env` als `ACTIONS_BACKUP_STORAGE`:

```sh
pveum acl modify /storage/nas-backup --users ai-actions@pve --roles PVEDatastoreUser
```

## Een bestaande installatie bijwerken

Zijn de rollen al eerder gemaakt, dan krijgen ze de nieuwe rechten zo (de tweede regel alleen als `AiOperate`
bestaat):

```sh
pveum role modify AiMachines --privs "VM.Snapshot VM.Backup" --append
pveum role modify AiOperate --privs "VM.Config.Disk VM.Config.Network VM.Config.Options VM.Snapshot \
  VM.Backup" --append
```

## Wat je altijd zelf doet

| Wat | Hoe je het zelf doet |
|---|---|
| Machines in de pool zetten | **Datacenter → ai → Members → Add**. |
| Cloud-images voorbereiden | Bij de opslag **Import** en **Snippets** aanvinken en het beeld ophalen ([stappen](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet)). |
| Iets op de monitor instellen | `server/.env` vul je zelf in. |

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

De rol krijgt ook de rechten voor functies die nog niet aanstaan. Een recht in Proxmox zet niets aan in de monitor:
scripts, automatisch installeren en de installerende AI hebben elk hun eigen instelling.
