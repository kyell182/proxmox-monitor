# Een locatie koppelen met de agent

Voor netwerken waar de monitor zelf niet bij kan, zoals een andere vestiging of een klant. De agent draait **in dat
netwerk**, vraagt de Proxmox daar lokaal om gegevens en stuurt ze **uitgaand over https** naar de monitor.
Er hoeft niets open te staan en het Proxmox-token verlaat het netwerk nooit.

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

De monitor maakt zelf nooit verbinding met de locatie. Standaard leest de agent alleen; wil je dat goedgekeurde
voorstellen daar ook uitgevoerd worden, zie [Voorstellen uitvoeren](#voorstellen-uitvoeren-op-de-locatie-optioneel).

## 1. Op de monitor: een token voor de locatie
Log in als beheerder, open **Instellingen → Verbindingen → Agents**, vul een locatie-id in (bijvoorbeeld `kantoor`)
en klik op **Token maken**.

| Over het token | Uitleg |
|---|---|
| Eén keer zichtbaar | Het wordt getoond samen met de regels voor `agent.env`. Kopieer ze meteen. |
| Opslag | De server bewaart alleen een hash, dus een gelekte database kan niet gebruikt worden om te melden. |
| Locatie-id | Mag alleen kleine letters, cijfers, `-` en `_` hebben. |
| Intrekken | Een token **intrekken** doe je op dezelfde pagina. Een herstart is niet nodig. |

## 2. In Proxmox van de locatie: een token met alleen leesrechten
Datacenter → Permissions → een gebruiker met rol **PVEAuditor** op `/`, en een API-token (Privilege Separation
uit, of de rol ook op het token). Kopieer het secret meteen.

## 3. Op de locatie: de agent starten
Op een kleine machine (LXC of VM) met Docker:

```
cp agent.env.example agent.env     # invullen: MONITOR_URL, AGENT_TOKEN, PROXMOX_*
mkdir certs                        # hierin het CA-bestand van de Proxmox (pve-root-ca.pem)
docker compose -f docker-compose.agent.yml up -d --build
```

Zonder Docker kan het ook: `python -m agent` in `server/`, met dezelfde instellingen in de omgeving.

| Instelling | Betekenis |
|---|---|
| `MONITOR_URL` | Adres van de monitor. Moet `https://` zijn (alleen `localhost` mag `http`). |
| `AGENT_TOKEN` | Het token van stap 1. |
| `PROXMOX_SITE_ID` | Moet gelijk zijn aan de locatie-id waarvoor het token is gemaakt. Anders weigert de monitor het (403). |
| `MONITOR_CA_FILE` | Alleen als de monitor een certificaat van een eigen bedrijfs-CA heeft. |
| `AGENT_INTERVAL_SECONDS` | Hoe vaak de stand gestuurd wordt, standaard 5. |
| `AGENT_HISTORY_SECONDS` | Hoe vaak de grafieken van week, maand en jaar volgen, standaard 300. |
| `HTTPS_PROXY` | Achter een bedrijfsproxy. |

## Wat de agent doet
| Situatie | Wat de agent doet |
|---|---|
| Altijd | Elke 5 seconden de stand versturen. De geschiedenis uit Proxmox volgt elke minuut (uur en dag) of elke 5 minuten (week, maand, jaar). |
| Een grafiek bekeken | De grafiek van één server, machine of opslag stuurt hij alleen als iemand ernaar kijkt: de monitor vraagt erom in zijn antwoord op een melding. De eerste keer duurt dat een paar seconden. |
| Monitor onbereikbaar | De agent probeert het opnieuw met oplopende wachttijd (tot 60 seconden). |
| 60 seconden geen melding | Dan toont de monitor de locatie als **stil** met de laatste cijfers. |

## De agent bijwerken

Werk de agent bij wanneer je de monitor bijwerkt, in de map van de agent:

```sh
git pull
docker compose -f docker-compose.agent.yml up -d --build
```

Een oudere agent blijft melden, maar nieuwe mogelijkheden ontbreken dan op die locatie, zoals machines maken
vanuit de monitor.

## Voorstellen uitvoeren op de locatie (optioneel)

Vraag je de assistent iets te veranderen op deze locatie, dan plant de agent het daar, jij keurt goed in de
monitor en de agent voert het uit. Er hoeft niets open te staan: de agent haalt de opdracht zelf op.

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

Een agent kan hetzelfde als de monitor zelf, maar de locatie beslist. Met alleen het token kan hij kleine
wijzigingen; al het andere staat uit tot het in `agent.env` op die locatie aangezet wordt.

| Instelling in `agent.env` | Wat er op die locatie kan |
|---|---|
| alleen `ACTIONS_TOKEN_*` | aan en uit, geheugen en processors, momentopnames, back-ups, VLAN |
| `ACTIONS_MANAGE=on` | schijf vergroten, tags, verwijderen van containers en VM's die de agent zelf maakte |
| `ACTIONS_CREATE=on` | containers, VM's en kopieën maken, en installeren vanaf een ISO |
| `ACTIONS_SCRIPTS=on` | pakketten en scripts, ook in een bestaande container met de tag `ai-scripts` |
| `ACTIONS_EXERCISES=on` | voor opleidingen en trainingen: een oefening met bewuste fouten |
| `INSTALL_URL=...` | Linux installeert zichzelf |

Meldregels en grenzen voor meldingen horen bij de monitor zelf. Voorstellen op een locatie met een agent doen de
assistent en het formulier in de webpagina, niet `/mcp` of de HTTP-API.

In het formulier kies je bovenaan de **Locatie**. Die keuze staat er zodra de monitor op meer dan één plaats
machines kan maken.

**Wachtwoorden:** je typt ze in de monitor, en ze gaan bij het goedkeuren over https naar de agent, die ze nodig
heeft. De monitor houdt ze alleen in het geheugen tot de agent de opdracht ophaalt en bewaart ze niet. Een account
per machine maakt de agent zelf; de lijst komt één keer terug op je scherm.

Nodig: **login** op de monitor, en op de locatie een tweede token dat alleen aan de machines in de pool mag. Dat kan
in één keer met [het script](proxmox-rechten.md) (`ACTIONS_TOKEN=agent`), of met de hand:

```sh
pveum pool add ai
pveum role add AiOperate --privs "VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory VM.Config.Network \
VM.Snapshot VM.Backup Pool.Audit"
pveum user add ai-actions@pve
pveum acl modify /pool/ai --users ai-actions@pve --roles AiOperate
pveum acl modify /nodes --users ai-actions@pve --roles PVEAuditor
pveum user token add ai-actions@pve agent --privsep 0
```

1. Zet de machines die de AI mag beheren in de pool: **Datacenter → ai → Members → Add → Virtual Machine**.
2. Zet in `agent.env` op de locatie `ACTIONS_TOKEN_ID` en `ACTIONS_TOKEN_SECRET`. Voor back-ups ook
   `ACTIONS_BACKUP_STORAGE`, met `pveum acl modify /storage/<naam> --users ai-actions@pve --roles PVEDatastoreUser`.
3. Voor VLAN's (mag, hoeft niet): zet in `agent.env` welke VLAN's hier gekozen mogen worden, bijvoorbeeld
   `ACTIONS_VLANS=10,20` (`0` voor "geen VLAN"), en geef het token recht op het netwerk:
   `pveum acl modify /sdn/zones/localnetwork --users ai-actions@pve --roles PVESDNUser`. Bestond de rol al, voeg
   het recht toe met `pveum role modify AiOperate --privs "VM.Config.Network" --append`. Meer uitleg in
   [opdrachten.md](opdrachten.md#vlans-laten-wijzigen-mag-hoeft-niet).
4. Start de agent opnieuw: `docker compose -f docker-compose.agent.yml up -d --build`.

In de monitor staat bij **Instellingen → Verbindingen → Agents** dan *voert voorstellen uit*, en bij de assistent
kan je op die locatie iets laten klaarzetten.

### Machines maken, schijven, tags en scripts

1. Geef het token op de locatie de rechten van de rol `AiMachines` uit
   [proxmox-handmatig.md](proxmox-handmatig.md#ai-opdrachten), op de pool, de opslag en de brug. Voor VM's uit een cloud-image en
   voor ISO's komen daar de rechten bij die daar bij
   [cloud-images](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet) en
   [automatisch installeren](machines.md#automatisch-installeren) staan.
2. Zet in `agent.env` de onderdelen aan die hier mogen (zie de tabel hierboven) en de opslag en brug
   (`ACTIONS_STORAGE`, `ACTIONS_BRIDGE`). Voor VM's uit een cloud-image ook `ACTIONS_VM_SNIPPET`.
3. Start de agent opnieuw.

De agent bewaart in het volume `agent_data` welke machines hij maakte en zijn sleutel voor scripts. Gooi dat volume
niet weg: daarna kan hij zijn eigen machines niet meer verwijderen.

**Scripts in een bestaande container:** zet de publieke sleutel van de agent in `/root/.ssh/authorized_keys` van die
container en geef ze de tag `ai-scripts`. De sleutel staat in het logboek van de agent:

```sh
docker compose -f docker-compose.agent.yml logs agent | grep "Key for scripts"
```

### Automatisch installeren op een locatie

Zet in `agent.env` `INSTALL_URL=http://<adres-van-de-agent>:8099` en start met het extra bestand, dat die poort
openzet:

```sh
docker compose -f docker-compose.agent.yml -f docker-compose.agent.install.yml up -d --build
```

Nieuwe VM's moeten dat adres kunnen bereiken. Draait er ook een script na de installatie, dan moet de agent de
VM's via SSH (poort 22) bereiken. Zet poort 8099 nooit open naar het internet.

[Eigen installers](installers.md) voor een locatie zet je in de map `installers/` op de machine van de agent.

### Veiligheid

| Onderwerp | Regel |
|---|---|
| Controle | De agent controleert zelf de pool, de rechten, de tags `ai-protected` en `ai-no-vlan` en zijn eigen lijst met VLAN's. Ook een aangepaste of gehackte monitor komt daar niet buiten. Wie de monitor beheerst, kan **binnen** de pool wel doen wat hierboven staat; zet er dus niet meer in dan nodig. |
| Uitvoeren | Er wordt uitgevoerd wat de agent zelf gepland had, één keer, binnen 10 minuten. |
| Grenzen | De grenzen zijn die van de locatie: standaard 20 machines per voorstel, 8 GB, 4 processors, 64 GB schijf en 1 machine tegelijk. Anders met `ACTIONS_MAX_...` in `agent.env`; de grenzen die in de monitor zelf zijn ingesteld, gelden niet op de locatie. |
| Wat aanstaat | Wie de monitor beheerst, kan op een locatie alles wat daar aanstaat. Met `ACTIONS_CREATE` en `ACTIONS_SCRIPTS` is dat ook machines maken en daarin scripts als root draaien. Zet dus alleen aan wat de locatie nodig heeft. |
| Uitzetten | Haal `ACTIONS_TOKEN_ID` uit `agent.env` en start de agent opnieuw, of verwijder het token in Proxmox. |

## Wat het niet doet
| Beperking | Uitleg |
|---|---|
| Certificaat | De agent controleert het certificaat van de Proxmox met het CA-bestand dat je opgeeft. Het controleren uitzetten kan niet. |
| Verkeer tussen VM's | Verkeer **tussen** VM's (wie praat met wie) kent de Proxmox-API niet. Daarvoor is de teller hieronder. |

## Verkeer tussen VM's en containers (optioneel)
`host/flow_collector.py` draait **op de Proxmox-host zelf**, als root. Hij telt met nftables hoeveel elke gast
naar elke andere stuurt: alleen afzender en ontvanger, nooit de inhoud, en hij wijzigt of blokkeert niets.
Alleen paren van twee gasten gaan naar de monitor, met het token van de locatie (**Instellingen → Verbindingen → Agents**). Leest de
monitor die Proxmox zelf, maak dan een token met de locatie-id van de verbinding.

Installeren:

```sh
scp host/flow_collector.py root@<proxmox>:/root/
ssh -t root@<proxmox> python3 /root/flow_collector.py install     # vraagt het adres en het token
```

Verwijderen:

```sh
ssh root@<proxmox> python3 /usr/local/lib/proxmox-monitor/flow_collector.py uninstall
```

| Onderwerp | Uitleg |
|---|---|
| Eigen CA | Heeft de monitor een certificaat van een eigen CA, installeer dan met `MONITOR_CA_FILE=/root/bedrijfs-ca.pem python3 flow_collector.py install`. |
| Wat gezien wordt | Verkeer tussen gasten op dezelfde server wordt gezien, ook tussen VLAN-leden op dezelfde brug. |
| Bruggen | Alleen bruggen met een naam `vmbr...` tellen mee (SDN-vnets niet). |
| Cluster | Op een cluster zet je hem op elke server. |
