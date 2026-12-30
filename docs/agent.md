# Een locatie koppelen met de agent

Voor netwerken waar de monitor zelf niet bij kan, zoals een andere vestiging of een klant. De agent draait **in dat
netwerk**, vraagt de Proxmox daar om gegevens en stuurt ze **uitgaand over https** naar de monitor. Er hoeft niets
open te staan en het Proxmox-token verlaat het netwerk nooit.

```mermaid
sequenceDiagram
    participant P as Proxmox van de locatie
    participant A as Agent
    participant M as Monitor
    loop elke 5 seconden
        A->>P: stand opvragen (alleen lezen)
        P-->>A: servers, opslag, VM's
        A->>M: melden over https, met het token van de locatie
        M-->>A: welke grafieken iemand bekijkt
    end
    Note over M: 60 seconden niets ontvangen: de locatie is "stil"
```

| Onderdeel | Nodig? |
|---|---|
| [Koppelen](#1-op-de-monitor-een-token-voor-de-locatie) (stap 1 tot 3) | ja |
| [Voorstellen uitvoeren](#voorstellen-uitvoeren-op-de-locatie-optioneel) | nee, standaard leest de agent alleen |
| [Verkeer tussen VM's](#verkeer-tussen-vms-en-containers-optioneel) | nee |

## 1. Op de monitor: een token voor de locatie

1. Log in als beheerder en open **Instellingen → Verbindingen → Agents**.
2. Vul een locatie-id in, bijvoorbeeld `kantoor` (kleine letters, cijfers, `-` en `_`).
3. Klik op **Token maken** en kopieer meteen de regels voor `agent.env`.

| Over het token | Uitleg |
|---|---|
| Eén keer zichtbaar | Daarna kan niemand het nog opvragen. |
| Opslag | De server bewaart alleen een hash, dus met een gelekte database kan niemand melden. |
| Intrekken | Op dezelfde pagina, zonder herstart. |

## 2. In Proxmox van de locatie: een token met alleen leesrechten

1. Ga naar **Datacenter → Permissions** en maak een gebruiker met rol **PVEAuditor** op `/`.
2. Maak een API-token. Zet **Privilege Separation** uit, of geef de rol ook aan het token.
3. Kopieer het secret meteen.

## 3. Op de locatie: de agent starten

Op een kleine machine (LXC of VM) met Docker.

**Instellingen klaarzetten:**

```sh
cp agent.env.example agent.env     # invullen: MONITOR_URL, AGENT_TOKEN, PROXMOX_*
mkdir certs                        # hierin het CA-bestand van de Proxmox (pve-root-ca.pem)
```

**Starten:**

```sh
docker compose -f docker-compose.agent.yml up -d --build
```

Zonder Docker kan het ook: `python -m agent` in `server/`, met dezelfde instellingen in de omgeving.

| Instelling | Betekenis |
|---|---|
| `MONITOR_URL` | Adres van de monitor. Moet `https://` zijn (alleen `localhost` mag `http`). |
| `AGENT_TOKEN` | Het token van stap 1. |
| `PROXMOX_SITE_ID` | Gelijk aan de locatie-id van het token, anders weigert de monitor (403). |
| `MONITOR_CA_FILE` | Alleen als de monitor een certificaat van een eigen bedrijfs-CA heeft. |
| `AGENT_INTERVAL_SECONDS` | Hoe vaak de stand gestuurd wordt, standaard 5. |
| `AGENT_HISTORY_SECONDS` | Hoe vaak de grafieken van week, maand en jaar volgen, standaard 300. |
| `HTTPS_PROXY` | Achter een bedrijfsproxy. |

## Wat de agent doet

| Wat | Wanneer |
|---|---|
| De stand versturen | elke 5 seconden |
| Geschiedenis van uur en dag | elke minuut |
| Geschiedenis van week, maand en jaar | elke 5 minuten |
| De grafiek van één server, machine of opslag | alleen als iemand ernaar kijkt; de eerste keer duurt dat een paar seconden |

| Als er iets misgaat | |
|---|---|
| Monitor onbereikbaar | De agent probeert opnieuw, met een oplopende wachttijd tot 60 seconden. |
| 60 seconden geen melding | De monitor toont de locatie als **stil**, met de laatste cijfers. |

## De agent bijwerken

Werk de agent bij wanneer je de monitor bijwerkt, in de map van de agent:

```sh
git pull
docker compose -f docker-compose.agent.yml up -d --build
```

Een oudere agent blijft melden, maar nieuwe mogelijkheden ontbreken dan op die locatie, zoals machines maken vanuit
de monitor.

## Voorstellen uitvoeren op de locatie (optioneel)

Je vraagt iets in de monitor, de agent plant het op de locatie, jij keurt goed en de agent voert het uit. Er hoeft
niets open te staan: de agent haalt de opdracht zelf op.

```mermaid
sequenceDiagram
    participant Y as Beheerder
    participant M as Monitor
    participant A as Agent
    participant P as Proxmox van de locatie
    A->>M: is er iets te doen?
    M-->>A: maak een voorstel
    A->>P: controleren (pool, rechten, tags)
    A-->>M: dit zou er gebeuren
    Y->>M: goedkeuren
    M-->>A: voer voorstel uit
    A->>P: uitvoeren wat in het voorstel staat
    A-->>M: resultaat
```

### Wat de locatie toelaat

De locatie beslist. Met alleen het token kan de agent kleine wijzigingen; al het andere staat uit tot het daar in
`agent.env` aangezet wordt.

| Instelling in `agent.env` | Wat er op die locatie kan |
|---|---|
| alleen `ACTIONS_TOKEN_*` | aan en uit, geheugen en processors, momentopnames, back-ups, VLAN |
| `ACTIONS_MANAGE=on` | schijf vergroten, tags, verwijderen van containers en VM's die de agent zelf maakte |
| `ACTIONS_CREATE=on` | containers, VM's en kopieën maken, en installeren vanaf een ISO |
| `ACTIONS_SCRIPTS=on` | pakketten en scripts, ook in een bestaande container met de tag `ai-scripts` |
| `ACTIONS_EXERCISES=on` | voor opleidingen en trainingen: een oefening met bewuste fouten |
| `INSTALL_URL=...` | Linux installeert zichzelf |

| Goed om te weten | |
|---|---|
| Login | De monitor heeft login nodig. |
| Locatie kiezen | Bovenaan het formulier, zodra er op meer dan één plaats machines gemaakt kunnen worden. |
| Waar je voorstelt | De assistent en het formulier, niet `/mcp` of de HTTP-API. |
| Meldregels en grenzen | Horen bij de monitor zelf. |
| Wachtwoorden | Je typt ze in de monitor. Ze gaan bij het goedkeuren over https naar de agent. De monitor houdt ze alleen in het geheugen tot de agent de opdracht ophaalt. |
| Een account per machine | Maakt de agent zelf; de lijst komt één keer terug op je scherm. |

### Een tweede token

De agent heeft een tweede token nodig dat alleen aan de machines in de pool mag. Kies één van de twee manieren.

**Met [het script](proxmox-rechten.md)**, met `ACTIONS_TOKEN=agent`.

**Of met de hand**, in de shell van de Proxmox van de locatie:

```sh
pveum pool add ai
pveum role add AiOperate --privs "VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory VM.Config.Network \
VM.Snapshot VM.Backup Pool.Audit"
pveum user add ai-actions@pve
pveum acl modify /pool/ai --users ai-actions@pve --roles AiOperate
pveum acl modify /nodes --users ai-actions@pve --roles PVEAuditor
pveum user token add ai-actions@pve agent --privsep 0
```

### Aanzetten

1. Zet de machines die de AI mag beheren in de pool: **Datacenter → ai → Members → Add → Virtual Machine**.
2. Zet in `agent.env` `ACTIONS_TOKEN_ID` en `ACTIONS_TOKEN_SECRET`.
3. Start de agent opnieuw:

```sh
docker compose -f docker-compose.agent.yml up -d --build
```

In de monitor staat bij **Instellingen → Verbindingen → Agents** dan *voert voorstellen uit*.

<details>
<summary>Back-ups (mag, hoeft niet)</summary>

Zet `ACTIONS_BACKUP_STORAGE` in `agent.env` en geef het token recht op die opslag:

```sh
pveum acl modify /storage/<naam> --users ai-actions@pve --roles PVEDatastoreUser
```

</details>

<details>
<summary>VLAN's (mag, hoeft niet)</summary>

1. Zet in `agent.env` welke VLAN's hier gekozen mogen worden, bijvoorbeeld `ACTIONS_VLANS=10,20` (`0` voor "geen
   VLAN").
2. Geef het token recht op het netwerk:

```sh
pveum acl modify /sdn/zones/localnetwork --users ai-actions@pve --roles PVESDNUser
```

3. Bestond de rol al, voeg dan het recht toe:

```sh
pveum role modify AiOperate --privs "VM.Config.Network" --append
```

Meer uitleg: [VLAN's laten wijzigen](opdrachten.md#vlans-laten-wijzigen-mag-hoeft-niet).

</details>

### Machines maken, schijven, tags en scripts

1. Geef het token de rechten van de rol `AiMachines` uit
   [proxmox-handmatig.md](proxmox-handmatig.md#ai-opdrachten), op de pool, de opslag en de brug.
2. Voor [cloud-images](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet) en
   [automatisch installeren](machines.md#automatisch-installeren) komen de rechten bij die daar staan.
3. Zet in `agent.env` de onderdelen aan die hier mogen (zie de tabel hierboven).
4. Vul `ACTIONS_STORAGE` en `ACTIONS_BRIDGE` in, voor cloud-images ook `ACTIONS_VM_SNIPPET`.
5. Start de agent opnieuw.

> De agent bewaart in het volume `agent_data` welke machines hij maakte en zijn sleutel voor scripts. Gooi dat
> volume niet weg: daarna kan hij zijn eigen machines niet meer verwijderen.

**Scripts in een bestaande container:**

1. Zoek de publieke sleutel van de agent in zijn logboek:

```sh
docker compose -f docker-compose.agent.yml logs agent | grep "Key for scripts"
```

2. Zet die in `/root/.ssh/authorized_keys` van de container.
3. Geef de container de tag `ai-scripts`.

### Automatisch installeren op een locatie

1. Zet in `agent.env` `INSTALL_URL=http://<adres-van-de-agent>:8099`.
2. Start met het extra bestand, dat die poort openzet:

```sh
docker compose -f docker-compose.agent.yml -f docker-compose.agent.install.yml up -d --build
```

| Netwerk | |
|---|---|
| Nieuwe VM's | Moeten dat adres kunnen bereiken. |
| Met een script erna | De agent moet de VM's via SSH (poort 22) bereiken. |
| Internet | Zet poort 8099 nooit open. |

[Eigen installers](installers.md) voor een locatie zet je in de map `installers/` op de machine van de agent.

### Veiligheid

| Onderwerp | Regel |
|---|---|
| Controle | De agent controleert zelf de pool, de rechten, de tags `ai-protected` en `ai-no-vlan` en zijn eigen lijst met VLAN's. Ook een aangepaste of gehackte monitor komt daar niet buiten. |
| Binnen de pool | Wie de monitor beheerst, kan daar alles wat op de locatie aanstaat. Met `ACTIONS_CREATE` en `ACTIONS_SCRIPTS` is dat ook machines maken en daarin scripts als root draaien. Zet alleen aan wat nodig is. |
| Uitvoeren | Wat de agent zelf gepland had, één keer, binnen 10 minuten. |
| Grenzen | Die van de locatie: standaard 20 machines per voorstel, 8 GB, 4 processors, 64 GB schijf en 1 machine tegelijk. Anders met `ACTIONS_MAX_...` in `agent.env`. De grenzen uit de monitor gelden hier niet. |
| Uitzetten | Haal `ACTIONS_TOKEN_ID` uit `agent.env` en start de agent opnieuw, of verwijder het token in Proxmox. |

## Wat het niet doet

| Beperking | Uitleg |
|---|---|
| Certificaat | De agent controleert het certificaat van de Proxmox met het CA-bestand dat je opgeeft. Uitzetten kan niet. |
| Verkeer tussen VM's | Wie met wie praat, kent de Proxmox-API niet. Daarvoor is de teller hieronder. |

## Verkeer tussen VM's en containers (optioneel)

`host/flow_collector.py` draait **op de Proxmox-host zelf**, als root. Hij telt met nftables hoeveel elke gast naar
elke andere stuurt: alleen afzender en ontvanger, nooit de inhoud. Hij wijzigt of blokkeert niets.

**Nodig:** het token van de locatie (**Instellingen → Verbindingen → Agents**). Leest de monitor die Proxmox zelf,
maak dan een token met de locatie-id van de verbinding.

**Installeren** (het vraagt het adres en het token):

```sh
scp host/flow_collector.py root@<proxmox>:/root/
ssh -t root@<proxmox> python3 /root/flow_collector.py install
```

**Verwijderen:**

```sh
ssh root@<proxmox> python3 /usr/local/lib/proxmox-monitor/flow_collector.py uninstall
```

| Onderwerp | Uitleg |
|---|---|
| Wat naar de monitor gaat | Alleen paren van twee gasten. |
| Wat gezien wordt | Verkeer tussen gasten op dezelfde server, ook tussen VLAN-leden op dezelfde brug. |
| Bruggen | Alleen bruggen met een naam `vmbr...` (geen SDN-vnets). |
| Cluster | Zet hem op elke server. |
| Eigen CA | Installeer met `MONITOR_CA_FILE=/root/bedrijfs-ca.pem python3 flow_collector.py install`. |
