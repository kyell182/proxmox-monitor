# Voorstel: oefeningen klaarzetten met AI

Een docent beschrijft in gewone taal welke oefening de klas nodig heeft. De AI maakt daarvan een voorstel, en
pas na toestemming van de docent wordt het uitgevoerd in Proxmox.

**Stand (29 december 2026):** het grootste deel is gebouwd, zie [opdrachten.md](../opdrachten.md).

| Gebouwd | Nog niet |
|---|---|
| containers en VM's maken, ook Linux dat zichzelf installeert | eerst één proefmachine met een tweede toestemming |
| sjablonen kopiëren, met een script erin | de opdracht voor de studenten laten schrijven |
| een eigen account per student | |
| [oefeningen met bewuste fouten](../machines.md#oefeningen-met-bewuste-fouten-voor-opleidingen) | |
| eigen machines weer verwijderen | |
| [locaties met een agent](../agent.md) | |

## De vaste regel

**Een AI verandert nooit iets op eigen houtje.** Dit geldt voor **elke AI**, van welk merk of model ook: een
eigen model op een AI-cluster van school, Claude, of wat later komt.

De regel zit daarom niet in de instructies aan het model, want een model kan die verkeerd begrijpen of
negeren. Hij zit in de monitor zelf:

| Onderwerp | Regel |
|---|---|
| Gereedschap | Een AI krijgt alleen gereedschap om te **lezen** en om een **voorstel** te maken. Gereedschap om iets uit te voeren bestaat niet voor een AI. |
| Uitvoeren | Uitvoeren kan alleen met een **knop in de webpagina**, door een ingelogde beheerder. "Ja" typen in een gesprek is niet genoeg. |
| Wat je ziet | Het voorstel toont wat er verandert, bij instellingen als oud en nieuw: `geheugen: 1 GB → 2 GB`. |
| Uitgevoerd | Uitgevoerd wordt precies wat getoond is. Elke wijziging aan het voorstel vraagt nieuwe toestemming. |
| Geldigheid | Een toestemming geldt één keer en vervalt na tien minuten. |
| Logboek | Er wordt bijgehouden wie wat goedkeurde en wanneer. |

**Waar de regel ophoudt:** hij geldt voor alles wat via de monitor gaat. Een AI die zelf een wachtwoord of
token van Proxmox krijgt, of via SSH op een server werkt, gaat buiten de monitor om. Geef een AI daarom geen
eigen toegang tot Proxmox.

## Voorbeeld

> Maak voor 12 studenten een oefening: een Linux-server met een webserver die niet start. Ze moeten de fout
> zoeken.

1. De AI stelt voor: 12 virtuele machines met namen per student, hun geheugen en netwerk, het script dat de
   fout inbouwt, en de opdracht voor de studenten.
2. De docent leest het voorstel en het script, past aan wat nodig is en keurt het goed.
3. Eerst wordt **één** proefmachine gemaakt. De docent test die.
4. Pas na een tweede toestemming volgen de andere elf.

De proefmachine is nodig omdat een AI fouten maakt: een script kan mislukken, of de ingebouwde fout kan niet
te vinden zijn.

## Wat de AI mag voorstellen

| Onderdeel | Voorbeeld |
|---|---|
| Machines klonen van een sjabloon | 12 keer de basis-Linux |
| Instellingen | processor, geheugen, schijf, netwerk (VLAN), starten |
| Accounts | een eigen wachtwoord per student |
| Binnenin de machine, met een script | webserver installeren en er een fout in zetten |
| Uitleg | de opdracht en wat de student moet opleveren |

Niet mogelijk: iets verwijderen dat de monitor niet zelf heeft aangemaakt, of werken op de Proxmox-server zelf.
Bestaande machines kan de AI alleen voorstellen te beheren als daar in Proxmox apart toegang voor gegeven is.

## Afgeschermd in Proxmox

Ook na toestemming is de ruimte beperkt:

| Afscherming | Regel |
|---|---|
| Token | Een **apart token** dat alleen mag werken in een eigen pool. Het token waarmee de monitor uitleest, blijft alleen-lezen. |
| Sjablonen | Alleen sjablonen met de tag `ai-template` kunnen gekloond worden, standaard hoogstens 20 machines per keer ([grenzen](../opdrachten.md#grenzen-en-controle-op-ruimte)). |
| Netwerk | De oefenmachines staan bij voorkeur op een eigen VLAN, los van de rest van het netwerk. |

## Bouwen in twee stappen

1. **Klonen en instellen:** aantal, namen, geheugen, netwerk en starten. Dit is op zichzelf al bruikbaar.
2. **Binnenin configureren:** de AI schrijft het script, met de proefmachine ertussen.

Nu maakt de monitor alle machines in één keer. Wie eerst wil proberen, stelt er eerst één voor en daarna de rest.
Na de les kunnen de machines die de monitor maakte weer verwijderd worden.

## Wat er nodig is in Proxmox

| Nodig voor | Wat |
|---|---|
| Containers | Voor oefeningen in containers: een besturingssysteem (CT-template) of een eigen container-sjabloon. |
| VM's | Voor oefeningen in VM's: een sjabloon met de **QEMU guest agent** en **cloud-init**. |
| Rechten | Een eigen pool en een token met rechten op alleen die pool. |
| Ruimte | Voldoende geheugen en opslag: elke virtuele machine neemt een deel in. |

## Vragen aan de docent

1. Hoeveel studenten en hoeveel oefeningen tegelijk?
2. Zijn virtuele machines nodig, of volstaan containers? Containers zijn lichter en sneller klaar.
3. Krijgt elke student een eigen wachtwoord, en hoe komt het bij de student?
4. Op welke Proxmox komen de oefeningen, en is er een apart netwerk voor?
5. Wie mag goedkeuren: alleen de docent, of ook anderen?
