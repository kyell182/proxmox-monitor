# Adressen voor andere programma's (API)

Voor wie de monitor wil gebruiken in n8n, Home Assistant, een script of een eigen dashboard. Alle adressen
staan achter het adres van de monitor, bijvoorbeeld `https://monitor.example`.

## Wat een programma kan lezen

Zet eerst een leessleutel aan: `READ_KEY` in `server/.env` (zie [mcp.md](mcp.md#1-aanzetten-met-een-sleutel)).

| Adres | Sleutel | Geeft |
|---|---|---|
| `GET /api/sites` | `READ_KEY` | Alle locaties met servers, opslag, VM's en containers, hardware en problemen |
| `GET /api/sites/{id}/history?timeframe=day` | `READ_KEY` | De grafiek van een hele locatie |
| `GET /api/sites/{id}/history/lines?timeframe=day&subject=lxc/100` | `READ_KEY` | De grafiek per server, VM, container of opslag |
| `POST /mcp` | `READ_KEY` | Dezelfde gegevens als gereedschap voor een AI ([mcp.md](mcp.md)) |
| `GET /healthz` | geen | `{"status": "ok"}` als de monitor draait |

De sleutel gaat mee in de header `Authorization: Bearer <sleutel>`:

```sh
curl -H "Authorization: Bearer $PROXMOX_MONITOR_KEY" https://monitor.example/api/sites
```

Met deze sleutel kan niets veranderd worden, hooguit iets voorgesteld. Hij toont wel alles van alle locaties, ook IP-adressen en
serienummers van schijven: bewaar hem als een wachtwoord.

### In n8n

1. Voeg een node **HTTP Request** toe, methode `GET`, met als URL `https://monitor.example/api/sites`.
2. Kies bij **Authentication** → **Generic Credential Type** → **Header Auth**.
3. Vul als naam `Authorization` in en als waarde `Bearer <sleutel>`.

n8n heeft ook een node voor MCP-clients; geef die `https://monitor.example/mcp` met dezelfde header.

### Wat `/api/sites` teruggeeft

Een lijst met per locatie onder meer:

| Veld | Inhoud |
|---|---|
| `id`, `name` | De locatie |
| `agentOnline`, `secondsSinceReport` | Of de cijfers vers zijn |
| `nodes` | Servers: `name`, `isOnline`, `cpu`, `memory`, `uptimeSeconds` |
| `guests` | VM's en containers: `name`, `kind`, `status`, `cpu`, `memory`, `downloadBitsPerSecond`, `uploadBitsPerSecond`, `tags`, `nics` (brug, VLAN, IP-adres) |
| `bridges`, `flows` | Netwerkbruggen, en wie met wie praat als de teller draait |
| `timeZone`, `utcOffsetMinutes` | Tijdzone van de Proxmox; `null` als die niet gelezen kan worden |
| `storage` | `name`, `usedBytes`, `totalBytes` |
| `hardware` | Schijven, pools, back-ups en mislukte taken; `null` zolang niet gelezen |
| `attention` | Wat nu aandacht vraagt; leeg is goed nieuws |

`cpu` en `memory` zijn een deel van 1: `0.25` is 25%.

### Grafieken opvragen

`{id}` is het veld `id` van een locatie uit `/api/sites`. `timeframe` is `hour`, `day` (standaard), `week`,
`month` of `year`.

```sh
curl -H "Authorization: Bearer $PROXMOX_MONITOR_KEY" \
  "https://monitor.example/api/sites/homelab/history?timeframe=week"
```

Elk punt in `points` heeft deze velden:

| Veld | Inhoud |
|---|---|
| `time` | seconden sinds 1970 |
| `cpu`, `memory`, `storage` | delen van 1 |
| `downloadBitsPerSecond`, `uploadBitsPerSecond` | verkeer in bits per seconde |

Bij `history/lines` herhaal je `subject`, hoogstens 8 keer per vraag: het `id` van een gast (`lxc/100`,
`qemu/101`), `node/<naam>` van een server of `storage/<id>` van een opslag. Bij een locatie met een agent is het
antwoord de eerste keer leeg: de agent stuurt de cijfers pas nadat erom gevraagd is. Vraag na enkele seconden
opnieuw.

## Iets voorstellen

Met dezelfde sleutel kan een programma onder `/api/propose/…` iets voorstellen, als de AI-opdrachten aanstaan.
Er verandert niets voordat een beheerder het goedkeurt. Staat de
[controle door een tweede AI](opdrachten.md#controle-door-een-tweede-ai-mag-hoeft-niet) aan, dan geeft een
afgekeurd voorstel status 409 met de reden. De adressen staan in [n8n.md](n8n.md#iets-voorstellen).

## De monitor laten melden (webhook)

In plaats van te blijven vragen kan de monitor zelf een adres aanroepen bij een probleem of een wachtend
voorstel: [n8n.md](n8n.md#meldingen-ontvangen-webhook).

## Andere adressen

Deze zijn er voor de webpagina, de agents en de tv-schermen. Ze kunnen bij een nieuwe versie veranderen.

| Adressen | Voor | Toegang |
|---|---|---|
| `/auth/…` | Inloggen en uitloggen | Authentik |
| `/api/stream` | De webpagina: live cijfers | Ingelogd |
| `/api/settings/…` | Pagina Instellingen | Ingelogde beheerder |
| `/api/assistant`, `/api/proposals…` | Assistent en voorstellen | Ingelogde beheerder |
| `/api/agent/report`, `/flows`, `/history/…`, `/lines/…`, `/commands`, `/proposals` | Agents melden zich | Token van de agent |
| `/api/screen…` | Tv-weergave, alleen kijken | Token uit de schermlink |
| `/api/pair` | Een tv die op een code wacht | Geen; een beheerder typt de code |

Een programma kan met de leessleutel dus lezen en voorstellen, maar geen voorstel goedkeuren. Goedkeuren kan
alleen een mens, met de knop in de webpagina.
