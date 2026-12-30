# Vragen stellen via Claude (MCP)

De monitor heeft een adres, `/mcp`, waarlangs Claude hem kan bevragen. Daarna kun je gewoon vragen:
"is er iets mis?" of "welke VM's staan uit op kantoor?".

Via MCP verandert er **niets uit zichzelf**. De AI leest, en als [AI-opdrachten](opdrachten.md) aan staan kan hij
nieuwe machines of een wijziging **voorstellen**; uitvoeren kan alleen een beheerder in de webpagina.

```mermaid
flowchart LR
    C["Claude"] -- "/mcp met sleutel" --> M["Monitor"]
    C -- "voorstel" --> K["Kaart in de webpagina"]
    B["Beheerder"] -- "keurt goed" --> K
```

| Gereedschap | Antwoordt op |
|---|---|
| `locaties` | Welke locaties zijn er, met servers, opslag en het aantal VM's en problemen |
| `problemen` | Wat vraagt nu aandacht, met advies |
| `gasten` | De VM's en containers, te filteren op locatie en op aan of uit |
| `hardware` | Schijven, ZFS-pools, back-ups, servergegevens en mislukte taken |
| `klok` | De datum en het uur, in UTC en op elke locatie (volgens de tijdzone van haar Proxmox) |
| `verloop` | Gemiddelde en hoogste belasting over een periode, en wanneer de opslag vol is |
| `ranglijst` | Welke machines in een periode het drukst waren |
| `verkeer_tussen_machines` | Welke machines nu met elkaar praten |

Met [AI-opdrachten](opdrachten.md) aan komen er deze bij. Geen ervan voert iets uit.

| Gereedschap | Doet |
|---|---|
| `sjablonen`, `beheerbare_machines` | Tonen wat er gekopieerd of beheerd kan worden |
| `stel_containers_voor`, `stel_vms_voor`, `stel_kopieen_voor` | Stellen nieuwe machines voor |
| `stel_aan_uit_voor`, `stel_wijziging_voor`, `stel_verwijderen_voor` | Stellen een wijziging aan bestaande machines voor |
| `stel_tags_voor`, `stel_momentopname_voor`, `stel_backup_voor` | Stellen tags, een momentopname of een back-up voor |
| `stel_vlan_voor` | Stelt een ander VLAN voor, uit de toegelaten VLAN's |
| `momentopnames`, `meldregels` | Tonen de momentopnames van een machine, en de meldregels en grenzen |
| `stel_schijf_voor`, `stel_terugzetten_voor`, `stel_script_voor` | Stellen een grotere schijf, terugzetten of een script voor |
| `stel_meldregel_voor`, `stel_grenzen_voor` | Stellen een meldregel of andere grenzen voor |
| `voorstel_status` | Zegt wat er van een voorstel geworden is |

## 1. Aanzetten met een sleutel

Zonder sleutel bestaat `/mcp` niet. Maak er een:

```sh
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Zet hem in `server/.env` als `READ_KEY=...` en start de monitor opnieuw.

Met deze sleutel kan iemand alle gegevens van alle locaties lezen, ook IP-adressen en serienummers van schijven.
Instellingen bekijken of veranderen kan er niet mee. Staan AI-opdrachten aan, dan kan er ook een voorstel mee
gedaan worden, maar niets goedgekeurd. Een nieuwe sleutel trekt de oude in.

## 2. Koppelen aan Claude Code

Zet in de map waarin je Claude Code gebruikt een bestand `.mcp.json`:

```json
{
  "mcpServers": {
    "proxmox-monitor": {
      "type": "http",
      "url": "https://monitor.example/mcp",
      "headers": { "Authorization": "Bearer ${PROXMOX_MONITOR_KEY}" }
    }
  }
}
```

Vul bij `url` het adres van de monitor in. Zet de sleutel in de omgevingsvariabele `PROXMOX_MONITOR_KEY`, zodat
hij niet in het bestand staat. Op Windows:

```powershell
setx PROXMOX_MONITOR_KEY "de-sleutel"
```

Sluit daarna Claude Code (of VS Code) helemaal af en open het opnieuw. Keur de server goed als Claude daarom
vraagt en controleer met `/mcp` of hij verbonden is.

Gebruik `http://` alleen voor een monitor op dezelfde machine: de sleutel gaat bij elke vraag mee.

Bij een test op dezelfde machine kent Windows een naam als `monitor.localhost` niet buiten de browser. Gebruik
dan `http://127.0.0.1/mcp` als `url` en zet bij `headers` ook `"Host": "monitor.localhost"`.

## Werkt het niet?

| Melding | Oplossing |
|---|---|
| `401` | De sleutel klopt niet, of Claude Code is na `setx` niet opnieuw gestart |
| `404` of `405` | `READ_KEY` staat niet in `server/.env`, of de monitor is daarna niet opnieuw gestart |
| Niet bereikbaar | Controleer het adres en of de monitor draait |
| `hardware` is leeg | De monitor heeft het nog niet gelezen, of de demogegevens staan aan |
