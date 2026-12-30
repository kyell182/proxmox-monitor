# Studie: netwerkapparatuur in de monitor

Een haalbaarheidsstudie van 14 december 2026. **Er is nog niets gebouwd.** Het doel: routers, switches en
accesspoints naast Proxmox zien, van meer dan één merk, veilig en zonder dat de monitor moeilijker wordt.

## Besluit

Haalbaar. De monitor wordt niet rond één merk gebouwd, maar rond algemene begrippen: toestel, poort, verbonden
apparaat, VLAN en internetverbinding. Elk merk is een aparte koppeling die zijn gegevens daarnaar vertaalt.

```mermaid
flowchart LR
    U[UniFi] --> M[Gemeenschappelijk netwerkmodel]
    S[SNMP] --> M
    K[Andere merken] --> M
    M --> P[Kaart, meldingen, overzicht]
```

Een koppeling zegt wat ze kan. Wat een merk niet levert, toont de monitor niet.

## Veiligheid

Deze regels gelden voor elke koppeling:

| Regel | Wat dat betekent |
|---|---|
| Standaard uit. | Zonder dat een beheerder het aanzet, gaat er niets naar een netwerktoestel. |
| Per locatie. | Aanzetten op de ene locatie doet niets op een andere. |
| Alleen opgegeven toestellen. | Geen netwerkscan; een gevonden buur wordt niet vanzelf bevraagd. |
| Alleen lezen. | De monitor verandert niets aan een toestel. Een account of sleutel krijgt de kleinste rechten die het merk toelaat. |
| De locatie beslist. | Bij een agent moet een koppeling ook in `agent.env` aanstaan, met de adressen en wachtwoorden daar. De centrale monitor kan het niet van buitenaf aanzetten. |
| Niet door een AI. | Een AI kan geen koppeling aanzetten, geen adres toevoegen en ziet geen sleutel. |
| Geheimen versleuteld | Bewaard, nooit terug naar de browser en nooit naar een ander adres dan waarvoor ze ingevuld zijn. |
| Certificaat altijd controleren. | Heeft een toestel een eigen certificaat, dan onthoudt de monitor het na bevestiging en weigert hij een ander. |

Extra voor SNMP, omdat bevragen zonder toestemming niet mag en bij een beveiligingsteam alarm kan geven:

| SNMP | Eis |
|---|---|
| Aanzetten | Een aparte schakelaar, met uitleg bij het aanzetten. |
| Versie | SNMPv3 als norm. Versie 2c stuurt het wachtwoord leesbaar over het netwerk en kan alleen na een aparte keuze met een waarschuwing. |
| Schrijven | Nooit een schrijfopdracht (SNMP SET). |

## Gebruiksgemak

| Onderwerp | Eis |
|---|---|
| Zonder koppeling | Zonder koppeling ziet de monitor er uit zoals nu: geen leeg tabblad, geen lege blokken. |
| Toevoegen | Een toestel toevoegen is drie stappen: merk kiezen, adres en sleutel invullen, **Testen**. |
| Testen | De test zegt in gewone taal wat gevonden is, wat dit merk niet levert en wat er mis is als het niet lukt. |
| Standaardkeuze | De veilige keuze staat vooraan ingevuld; wie niets aanpast, zit goed. |
| Sleutel vinden | Bij de velden staat waar je de sleutel in de app van het merk vindt. |
| Onbereikbaar | Is een toestel onbereikbaar, dan werkt de rest van de monitor gewoon door. |

## UniFi (eerste koppeling)

Test-toestel: een Dream Router 7. De API op het toestel werkt met een sleutel, aangemaakt in de Network-app.

| Gegeven | Bruikbaar voor |
|---|---|
| Toestellen, met processor, geheugen, uptime en snelheid van de uplink | status en meldingen bij uitval |
| Verbonden apparaten, met IP, MAC en via welk toestel | VM's en containers op MAC koppelen, de router op de kaart |
| Netwerken met VLAN-nummer (vanaf Network 10) | tonen welke VLAN's echt bestaan |
| Internetverbindingen | zien welke er zijn |

Nog na te gaan op het toestel zelf, vóór het bouwen:

1. Is per VLAN te lezen of er DHCP is? Dan kan de monitor vooraf waarschuwen als een container geen adres zou krijgen.
2. Kan de sleutel alleen-lezen zijn? De API kan ook dingen wijzigen.
3. Welk certificaat toont het toestel, en blijft het na een update hetzelfde?
4. Is er geschiedenis van verkeer, of alleen de huidige waarden? In het tweede geval bouwt de monitor die zelf op.

De gegevens hierboven komen uit projecten van anderen, niet uit de specificatie van Ubiquiti:
[ui-network-mcp](https://github.com/henrik-dmg/ui-network-mcp),
[unifi-agent](https://github.com/kjmagnan1s/unifi-agent/blob/main/docs/API_REFERENCE.md),
[unifi-network-api-reference](https://github.com/gigabrit/unifi-network-api-reference/blob/main/unifi-network-api.md),
[ha-unifi-insights](https://deepwiki.com/ruaan-deysel/ha-unifi-insights/10.2-api-endpoints) en
[Getting Started van Ubiquiti](https://developer.ui.com/unifi-api/gettingstarted).

## Andere merken

Niet nagezocht; dit is algemene kennis die vóór het bouwen gecontroleerd moet worden.

| Koppeling | Voor | Opmerking |
|---|---|---|
| SNMP | bijna alle beheerde switches en routers | minder detail; vraagt waarschijnlijk een nieuwe dependency |
| Meraki | Cisco Meraki | API in de cloud, met een limiet op het aantal vragen |
| MikroTik | RouterOS 7 | REST-API op het toestel |
| FortiGate, Aruba | Fortinet, HPE | eigen REST-API's |
| OPNsense | open-source firewall | eigen API |

Een merk heet pas ondersteund als het op een echt toestel getest is.

## Volgorde van bouwen

1. Een korte proef op de Dream Router 7 voor de vier open vragen. De sleutel gaat in een lokaal bestand, niet in een
   chat of in git.
2. Het gemeenschappelijke model en UniFi: toestellen met status en meldingen.
3. De kaart: router en switches boven de servers.
4. VLAN's en waarschuwingen bij nieuwe containers.
5. SNMP, met de schakelaar en de regels hierboven.
6. Andere merken, als een klant ze nodig heeft.

Bij honderden toestellen moeten het meten trager en de kaart anders (filteren, groeperen): de huidige kaart is daar
niet op gemaakt.
