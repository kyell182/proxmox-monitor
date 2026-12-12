# Een locatie koppelen met de agent

Voor netwerken waar de monitor zelf niet bij kan, zoals een school of een klant. De agent draait **in dat
netwerk**, vraagt de Proxmox daar lokaal om gegevens en stuurt ze **uitgaand over https** naar de monitor.
Er hoeft niets open te staan en het Proxmox-token verlaat het netwerk nooit.

## 1. Op de monitor: een token voor de locatie
In `server/` (of in de container):

```
python -m reports.make_token school
```

- Het **token** geef je aan de agent (één keer getoond, daarna weg). Bewaar het in een wachtwoordmanager.
- De **regel** `school:<hash>` zet je in `server/agent-tokens/tokens.txt`. Alleen de hash staat op de server,
  dus een gelekt bestand kan niet gebruikt worden om te melden.
- De locatie-id (`school`) mag alleen kleine letters, cijfers, `-` en `_` hebben.
- Een token **intrekken** doe je door zijn regel te verwijderen. Een herstart is niet nodig.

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

## Wat het niet doet
- De agent controleert het certificaat van de Proxmox met het CA-bestand dat je opgeeft. Het controleren
  uitzetten kan niet.
- Verkeer **tussen** VM's (wie praat met wie) kent de Proxmox-API niet. Daarvoor is de teller hieronder.

## Verkeer tussen VM's en containers (optioneel)
`host/flow_collector.py` draait **op de Proxmox-host zelf**, als root. Hij telt met nftables hoeveel elke gast
naar elke andere stuurt: alleen afzender en ontvanger, nooit de inhoud, en hij wijzigt of blokkeert niets.
Alleen paren van twee gasten gaan naar de monitor, met hetzelfde token als de locatie.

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
