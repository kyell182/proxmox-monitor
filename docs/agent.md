# Een locatie koppelen met de agent

Voor netwerken waar de monitor zelf niet bij kan, zoals een school of een klant. De agent draait **in dat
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
    end
    Note over M: 60 seconden niets ontvangen: de locatie is "stil"
```

De monitor maakt zelf nooit verbinding met de locatie.

## 1. Op de monitor: een token voor de locatie
Log in als beheerder, open **Instellingen**, vul bij **Agents** een locatie-id in (bijvoorbeeld `school`) en
klik op **Token maken**.

- Het **token** wordt één keer getoond, samen met de regels voor `agent.env`. Kopieer ze meteen.
- De server bewaart alleen een hash, dus een gelekte database kan niet gebruikt worden om te melden.
- De locatie-id mag alleen kleine letters, cijfers, `-` en `_` hebben.
- Een token **intrekken** doe je op dezelfde pagina. Een herstart is niet nodig.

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
| `HTTPS_PROXY` | Achter een bedrijfsproxy. |

## Wat de agent doet
- Elke 5 seconden de stand versturen. De geschiedenis uit Proxmox volgt elke minuut (uur en dag) of elke
  5 minuten (week, maand, jaar).
- Is de monitor niet bereikbaar, dan probeert hij het opnieuw met oplopende wachttijd (tot 60 seconden).
- Meldt hij 60 seconden niets, dan toont de monitor de locatie als **stil** met de laatste cijfers.

## Bijwerken
Werk de agent samen met de monitor bij, anders ontbreken nieuwe cijfers. In de map van de agent:

```
git pull
docker compose -f docker-compose.agent.yml up -d --build
```

## Wat het niet doet
- De grafieken van zo'n locatie tonen alleen de totalen, niet per server, machine of opslag.
- De agent controleert het certificaat van de Proxmox met het CA-bestand dat je opgeeft. Het controleren
  uitzetten kan niet.
- Verkeer **tussen** VM's (wie praat met wie) kent de Proxmox-API niet. Daarvoor is de teller hieronder.

## Verkeer tussen VM's en containers (optioneel)
`host/flow_collector.py` draait **op de Proxmox-host zelf**, als root. Hij telt met nftables hoeveel elke gast
naar elke andere stuurt: alleen afzender en ontvanger, nooit de inhoud, en hij wijzigt of blokkeert niets.
Alleen paren van twee gasten gaan naar de monitor, met het token van de locatie (**Instellingen > Agents**). Leest de
monitor die Proxmox zelf, maak dan een token met de locatie-id van de verbinding.

```
scp host/flow_collector.py root@<proxmox>:/root/
ssh -t root@<proxmox> python3 /root/flow_collector.py install     # vraagt het adres en het token
ssh root@<proxmox> python3 /usr/local/lib/proxmox-monitor/flow_collector.py uninstall
```

- Heeft de monitor een certificaat van een eigen CA, installeer dan met
  `MONITOR_CA_FILE=/root/bedrijfs-ca.pem python3 flow_collector.py install`.
- Verkeer tussen gasten op dezelfde server wordt gezien, ook tussen VLAN-leden op dezelfde brug.
- Alleen bruggen met een naam `vmbr...` tellen mee (SDN-vnets niet).
- Op een cluster zet je hem op elke server.
