# Koppelen met n8n

n8n (of een ander programma dat met HTTP en webhooks werkt) kan op drie manieren met de monitor samenwerken:

| Richting | Wat | Waarmee |
| --- | --- | --- |
| Monitor → n8n | Een probleem is nieuw of opgelost, of een voorstel wacht op goedkeuring | de webhook |
| n8n → monitor | Locaties, problemen, gasten en grafieken lezen | de leessleutel |
| n8n → monitor | Iets voorstellen: een container, een kopie, aan of uit | de leessleutel |

```mermaid
flowchart LR
    M["Monitor"] -- "webhook: probleem of voorstel" --> N["n8n"]
    N -- "lezen en voorstellen" --> M
    B["Beheerder"] -- "keurt goed in de monitor" --> M
```

**Goedkeuren kan niet via n8n.** Een voorstel wordt alleen uitgevoerd als een beheerder in de monitor op de knop drukt. Een workflow kan dus wel een voorstel klaarzetten en een bericht met de link sturen.

## Klaargemaakte workflows

In n8n: **Workflows → Import from file**.

| Bestand | Wat het doet |
| --- | --- |
| [meldingen.json](n8n/meldingen.json) | ontvangt de webhook van de monitor |
| [dagelijks-overzicht.json](n8n/dagelijks-overzicht.json) | leest elke ochtend alle locaties en maakt er een kort bericht van |
| [voorstel.json](n8n/voorstel.json) | stelt voor om een machine te starten |

Vervang in de nodes `https://monitor.voorbeeld.be` door het adres van de eigen monitor, en het laatste blok door Telegram, Teams, Discord, mail of wat gewenst is.

## Meldingen ontvangen (webhook)

1. Kies een geheim van minstens 16 tekens, bijvoorbeeld de uitvoer van `openssl rand -hex 24`.
2. In n8n: importeer `meldingen.json`, open de node **Melding van de monitor** en maak een **Header Auth**-credential met naam `X-Monitor-Secret` en als waarde het geheim.
3. Zet de workflow aan en kopieer de **Production URL** van de node (niet de test-URL).
4. In de monitor: **Instellingen → E-mail en webhook → Webhook (n8n)**. Vul het adres en hetzelfde geheim in, sla op en druk op **Proefbericht**.
5. Vink bij de gewenste **meldregels** "Ook naar de webhook (n8n)" aan. Een e-mailadres is dan niet nodig.

Het adres moet met `https://` beginnen. `http://` mag alleen binnen het eigen netwerk (een privé-IP-adres of een naam zonder punt).

### Wat er binnenkomt

Elk bericht heeft een `event` en een kant-en-klare Nederlandse `text`. In n8n staat alles onder `body`, dus bijvoorbeeld `{{ $json.body.text }}`.

| `event` | Wanneer | Verder in het bericht |
| --- | --- | --- |
| `problems` | volgens een meldregel is er iets nieuw of opgelost | `rule`, `new[]`, `solved[]`, `monitor` |
| `proposal_waiting` | een AI of programma stelt iets voor | `proposal` (`id`, `location`, `askedBy`, `kind`, `names`, `changes`, `warnings`, `hasScript`, `validUntil`), `monitor` |
| `test` | de knop Proefbericht | `monitor` |

Elk probleem in `new` en `solved` heeft deze velden:

| Veld | Inhoud |
|---|---|
| `location`, `locationId` | de locatie: naam en id |
| `severity` | `error` of `warning` |
| `reason` | het soort probleem |
| `subject` | waarover het gaat |
| `title`, `advice` | de tekst en wat je kan doen |
| `tags` | de tags van de machine |
| `since` | sinds wanneer |

Een probleem wordt na de wachttijd van de regel één keer gemeld, en "opgelost" pas als het 5 minuten weg is. Komt een bericht niet aan, dan probeert de monitor het na een minuut opnieuw. Voor een voorstel gebeurt dat niet: het verloopt na 10 minuten. De tekst van een script gaat nooit mee.

## Gegevens lezen

Zet `READ_KEY` in `server/.env` (zie [mcp.md](mcp.md)). Gebruik in n8n een **HTTP Request**-node met **Header Auth**: naam `Authorization`, waarde `Bearer <leessleutel>`. Welke adressen er zijn staat in [api.md](api.md).

## Iets voorstellen

Dit werkt alleen als de AI-opdrachten aanstaan (zie [opdrachten.md](opdrachten.md)) en `READ_KEY` gezet is. Dezelfde sleutel, dezelfde Header Auth.

| Adres | Body (JSON) |
| --- | --- |
| `POST /api/propose/power` | `{"machines": ["web-01"], "command": "starten"}` (ook `afsluiten`, `herstarten`, `hard_uitzetten`) |
| `POST /api/propose/change` | `{"machine": "web-01", "memoryMb": 2048, "cores": 2}` |
| `POST /api/propose/containers` | `{"osTemplate": "debian-13", "count": 2, "name": "les"}` (ook `memoryMb`, `cores`, `diskGb`, `vlan`, `start`, `nesting`, `script`, `explanation`; `nesting` staat aan, `false` zet het uit; `fixedAddress`, `firstId` en `tags`, zie onder) |
| `POST /api/propose/vms` | `{"image": "debian-13", "count": 2, "name": "web"}` (ook `memoryMb`, `minimumMemoryMb`, `cores`, `diskGb`, `vlan`, `start`, `script`, `explanation`, `fixedAddress`, `firstId`, `tags`) |
| `POST /api/propose/copies` | `{"template": "web-sjabloon", "count": 10, "name": "web"}` (ook `memoryMb`, `minimumMemoryMb` (alleen VM), `cores`, `start`, `fixedAddress`, `firstId`, `tags`) |
| `POST /api/propose/delete` | `{"machines": ["les-01"]}` |
| `POST /api/propose/tags` | `{"machines": ["web-01"], "add": ["project-x"], "remove": []}` |
| `POST /api/propose/vlan` | `{"machines": ["web-01"], "vlan": 20}` (0 = geen VLAN; ook `card`, standaard `net0`) |
| `POST /api/propose/snapshot` | `{"machines": ["web-01"], "name": "voor-update"}` (naam mag weg) |
| `POST /api/propose/backup` | `{"machines": ["web-01"]}` |
| `POST /api/propose/disk` | `{"machine": "web-01", "sizeGb": 32}` (de nieuwe grootte) |
| `POST /api/propose/rollback` | `{"machine": "web-01", "snapshot": "voor-update"}` |
| `POST /api/propose/script` | `{"machine": "test-01", "script": "apt-get install -y nginx", "explanation": "webserver"}` |
| `POST /api/propose/rule` | `{"name": "Gezinsbord", "reasons": ["guest_stopped"], "tags": ["gezin"]}` (ook `locations`, `delayMinutes`, `sendResolved`, `mail`, `webhook`, `enabled`) |
| `POST /api/propose/thresholds` | `{"memoryPercent": 95, "storagePercent": 85}` |
| `GET /api/propose/snapshots/{machine}` | welke momentopnames een machine heeft |
| `GET /api/propose/rules` | de meldregels en grenzen, zonder e-mailadressen |
| `GET /api/propose/templates` | welke sjablonen en besturingssystemen er zijn |
| `GET /api/propose/machines` | welke machines te beheren zijn |
| `GET /api/propose/status/{id}` | of een voorstel nog wacht, uitgevoerd of afgewezen is |

`tags` is een lijst, bijvoorbeeld `["project-x", "ai-no-delete"]`.

`firstId` is het CT- of VM-nummer van de eerste machine (100 of hoger); de volgende tellen door. Zonder kiest
Proxmox de nummers. Is een nummer niet vrij, dan komt er geen voorstel.

Zonder `fixedAddress` krijgt een nieuwe machine haar adres via DHCP. Met een vast adres
([buiten het DHCP-bereik](machines.md#een-vast-adres-geven)) tellen meerdere machines door vanaf het eerste:

```json
{"image": "debian-13", "count": 2, "name": "les",
 "fixedAddress": {"ip": "192.168.0.50/24", "gateway": "192.168.0.1", "dns": "192.168.0.1"}}
```

Een geslaagd voorstel geeft status `201` met `voorstel` (met onder meer `id` en `state`) en `letOp`. Status `409` met `detail` betekent geweigerd (bijvoorbeeld een onbekende machine), `422` een ongeldige waarde, `401` een verkeerde sleutel. Dezelfde grenzen gelden als voor een AI, en er kunnen hoogstens 20 voorstellen tegelijk wachten.

Wie de leessleutel heeft kan dus voorstellen doen, maar niets uitvoeren. Behandel de sleutel toch als een wachtwoord.
