# Rechten in Proxmox

Een script maakt in Proxmox aan wat de monitor nodig heeft. Het voegt alleen toe en verwijdert niets, dus opnieuw
uitvoeren mag. Liever zelf typen: [met de hand](proxmox-handmatig.md).

```mermaid
flowchart LR
    M["Monitor"] -- "altijd" --> R["monitor@pve<br/>alleen lezen"]
    M -- "na Goedkeuren" --> W["ai-actions@pve<br/>alleen in de pool ai"]
```

## 1. Kies

| Keuze | De monitor kan |
|---|---|
| `lezen` | alleen meekijken |
| `alles` | ook goedgekeurde AI-opdrachten uitvoeren |

## 2. Zet het script op Proxmox

Open in de webinterface de node → **Shell**, maak het bestand, plak de inhoud van
[`host/proxmox-rights.sh`](../host/proxmox-rights.sh) erin en bewaar. Lees het even door: het draait als root.

```sh
nano proxmox-rights.sh
```

## 3. Proefdraaien

Dit toont wat er zou gebeuren en wijzigt niets.

```sh
DRY=ja sh proxmox-rights.sh alles
```

## 4. Uitvoeren

```sh
sh proxmox-rights.sh alles
```

## 5. Invullen in de monitor

Proxmox toont elk **geheim** (`value`) maar één keer. Onderaan staat het certificaat.

| Wat je kreeg | Waar het komt |
|---|---|
| `monitor@pve!web` en zijn geheim | **Instellingen → Verbindingen → Verbinding toevoegen** |
| `ai-actions@pve!monitor` en zijn geheim | `server/.env`: `ACTIONS_TOKEN_ID` en `ACTIONS_TOKEN_SECRET` |
| Het certificaat | bij de verbinding, en als bestand in `server/certs/` |

Zet een geheim nooit in git of in een chat. Kwijt? Verwijder het token onder **Datacenter → Permissions → API
Tokens** en voer het script opnieuw uit.

## Aanpassen aan jouw Proxmox

Zet de instelling voor het commando. Het script zelf hoef je niet te wijzigen.

```sh
STORAGE="local-lvm ssd" sh proxmox-rights.sh alles
```

| Wat je wil | Zet ervoor | Zonder dit |
|---|---|---|
| Andere of meer opslag voor schijven | `STORAGE="local-lvm ssd"` | `local-lvm` |
| Andere opslag voor sjablonen en ISO's | `TEMPLATE_STORAGE=nas` | `local` |
| Back-ups laten starten | `BACKUP_STORAGE=nas-backup` | geen back-ups |
| Alleen een bepaalde brug | `NETWORK=/sdn/zones/localnetwork/vmbr1` | alle bruggen |
| Een andere pool | `POOL=lab` | `ai` |
| Bestaande machines laten beheren | `MANAGE="103 105"` | alleen de pool |
| Niets installeren (geen ISO's of cloud-images) | `INSTALL=nee` | wel |
| Een eigen leesgebruiker | `READER=kijker@pve READER_TOKEN=scherm` | `monitor@pve`, `web` |

De namen `ssd`, `nas`, `vmbr1`, `lab`, `103` en `kijker` zijn voorbeelden. `pvesm status` toont jouw opslag; bestaat
een opslag niet, dan stopt het script voor het iets aanmaakt.

Gebruik je een andere pool, opslag of token, zet dat dan ook in `server/.env`.

<details>
<summary>Het script vanaf een andere computer uitvoeren</summary>

Vanaf een Linux- of Mac-computer met deze map (PowerShell kent de `<` niet):

```sh
ssh root@<proxmox> sh -s -- alles < host/proxmox-rights.sh
```

Een waarde met spaties krijgt dan twee paar aanhalingstekens:

```sh
ssh root@<proxmox> 'STORAGE="local-lvm ssd"' sh -s -- alles < host/proxmox-rights.sh
```

</details>

<details>
<summary>Namen van gebruikers, rollen en rechten wijzigen</summary>

| Instelling | Zonder dit |
|---|---|
| `ACTOR`, `ACTIONS_TOKEN` | `ai-actions@pve`, `monitor` (op een [agentlocatie](agent.md): `agent`) |
| `ROLE`, `OPERATE_ROLE` | `AiMachines`, `AiOperate` |
| `BASE_PRIVS`, `INSTALL_PRIVS`, `OPERATE_PRIVS` | de [rechten](proxmox-handmatig.md#wat-elk-recht-doet) uit het script |

</details>
