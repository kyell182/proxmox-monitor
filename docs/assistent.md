# De assistent in de webpagina

Met de knop **Assistent** bovenaan, tabblad **Vragen**, stel je vragen in gewone taal, zoals "is er iets mis?" of "welke VM's staan
uit?". Het antwoord komt van een AI-model dat je zelf kiest, bijvoorbeeld op een eigen AI-server.

```mermaid
flowchart LR
    V["Jij vraagt"] --> A["AI-model"]
    A -- "leest" --> M["Monitor"]
    A --> W["Antwoord"]
    A -- "iets veranderen" --> K["Voorstel: kaart"]
    K --> G["Beheerder keurt goed"]
```

| Onderwerp | Hoe het werkt |
|---|---|
| Alleen lezen | Uit zichzelf **leest hij alleen**. Er verandert niets in Proxmox zonder dat een beheerder een voorstel goedkeurt. |
| Terugkijken | Hij kan ook terugkijken: "welke machine was deze week het drukst?", "wanneer is mijn opslag vol?", "wie praat met wie?" of "wat kan er beter?". |
| Tijd | Hij kent de datum en het uur, van je eigen toestel en van elke locatie, ook als die in een andere tijdzone ligt. |
| Wie | Alleen beheerders zien de knop, en op een tv-scherm staat hij niet. |
| Locatie | Bovenaan staat over welke **locatie** je vraagt: die waar je op de pagina naar kijkt, of **Alle locaties** op het overzicht. Je kan er ook een andere kiezen. De assistent ziet dan alleen die locatie. |
| Iets klaarzetten | Iets laten klaarzetten kan bij de locatie van het token voor [opdrachten](opdrachten.md), en bij locaties waar de [agent voorstellen uitvoert](agent.md#voorstellen-uitvoeren-op-de-locatie-optioneel). De monitor herkent die aan de namen van de servers; hebben meer locaties dezelfde namen, vul dan `ACTIONS_SITE_ID` in. |
| Grootte | Met **Groter** wordt het venster breder en hoger; de browser onthoudt dat. |
| Toetsen en knoppen | **Enter** stuurt je vraag, **Shift+Enter** begint een nieuwe regel. Met **Stop** breek je een antwoord af, met **Nieuw gesprek** begin je opnieuw. |
| Voorstellen | Een voorstel dat wacht verschijnt als kaart **in het gesprek**: daar keur je het goed of wijs je het af. Oudere voorstellen staan onder **Geschiedenis**. |
| Formulier | Stuur je het formulier in, dan sta je meteen weer in het gesprek. Zolang de monitor en de tweede AI kijken, staat er een kaart met een bewegende balk; wordt het geweigerd, dan lees je daar waarom. |
| Controle | Van de controle zie je één regel, bv. `goed · 7/7 in orde`. Klik erop voor de criteria en de redenen. |
| Tabblad Nieuw | Kunnen er machines gemaakt worden, hier of op een [locatie met een agent](agent.md), dan staat er ook een tabblad **Nieuw** met een [invulformulier](machines.md#zelf-iets-aanmaken-met-het-formulier). |
| Model | Mag de sleutel meer modellen gebruiken, dan kies je bovenaan het venster welk model antwoordt. `AI_MODEL` is de standaard. |
| Bewaren | Gesprekken worden niet bewaard: na het herladen van de pagina is het venster leeg. |
| Limiet | Er zijn hoogstens 60 vragen per uur. |

## Instellen

Nodig is een server met een **OpenAI-compatibele API** (LiteLLM, vLLM, Ollama, ...) en een model dat
**tool calling** kan. Zonder dat kan het model de gegevens niet opzoeken.

Vul het in de browser in onder **Instellingen → AI** (rechtsboven, onder het tandwiel). **Testen** stuurt één
korte vraag naar het model. Herlaad na het opslaan de pagina om de knop te zien. De sleutel wordt versleuteld
bewaard en nooit teruggegeven; verander je het adres, dan vul je de sleutel opnieuw in.

Liever in een bestand? Zet het in `server/.env` en start de monitor opnieuw. Dit gaat voor: in de browser is het
dan niet te veranderen.

```
AI_URL=https://adres-van-de-ai-server/v1
AI_MODEL=naam-van-het-model
AI_KEY=de-sleutel
```

Zonder model is er geen knop. `http://` mag alleen binnen het eigen netwerk. De sleutel blijft op de server
en komt nooit in de browser.

Gebruikt de AI-server virtuele sleutels (LiteLLM), maak dan een aparte sleutel voor de monitor met een budget, en
sta alleen de modellen toe die gebruikt mogen worden. Een gateway kan ook modellen van externe aanbieders
bevatten: die kosten geld en de gegevens verlaten dan de eigen server.

## Welke gegevens gaan naar het model

Alleen wat nodig is om te antwoorden.

| Gaat mee | Gaat niet mee |
|---|---|
| namen van locaties, servers, VM's en containers | IP-adressen |
| status en belasting | serienummers |
| opslag, meldingen, schijven en back-ups |  |

De AI-server kan vragen en antwoorden wel bijhouden; spreek dat af voor je gegevens van een organisatie of klant
gebruikt.

## Iets laten klaarzetten

Staan [AI-opdrachten](opdrachten.md) aan, dan kan de assistent ook **voorstellen** doen. Er gebeurt pas iets als een
beheerder het voorstel goedkeurt, in hetzelfde venster: op de kaart in het gesprek of onder **Geschiedenis**. Wat er
precies mag staat in [opdrachten.md](opdrachten.md#wat-de-ai-kan-voorstellen).

Installeren vanaf een ISO (zelf of automatisch) en een oefening met bewuste fouten kunnen alleen via het
[formulier](machines.md#zelf-iets-aanmaken-met-het-formulier). Vraag je erom, dan wijst de assistent daarheen.

Een AI-model kan beweren dat het iets heeft klaargezet of gedaan terwijl dat niet zo is. Daarom schrijft de
monitor zelf onder zo'n antwoord wat er echt klaarstaat, onder een streep, met **Monitor:** ervoor.
Vertrouw op die regel en op de **kaart**, niet op de tekst van het model.

Een beheerder kan elk voorstel eerst door een tweede AI laten controleren:
[opdrachten.md](opdrachten.md#controle-door-een-tweede-ai-mag-hoeft-niet). Het antwoord duurt dan wat langer.

## Werkt het niet?

| Melding | Oplossing |
|---|---|
| Geen knop | Er is geen model ingesteld, de pagina is niet herladen, of je bent geen beheerder |
| Stuurt door naar een aanmeldpagina | `AI_URL` is de beheerpagina achter een login; gebruik het adres van de API |
| Weigerde de vraag (HTTP 401) | De sleutel klopt niet of mag dit model niet gebruiken |
| Weigerde de vraag (HTTP 404) | Controleer `AI_URL` (vaak eindigt die op `/v1`) en `AI_MODEL` |
| Brak het antwoord af | De AI-server stopte halverwege; achter *De AI-server meldt* staat waarom, ook in het logboek |
| Niet bereikbaar | De monitor kan de AI-server niet bereiken, bijvoorbeeld van buiten het netwerk waar die staat |
