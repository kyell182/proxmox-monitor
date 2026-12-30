# Problemen oplossen

Begin altijd in het logboek van de monitor, in de map van de monitor:

```sh
docker compose logs monitor --tail 100
```

## Waar zit het probleem?

```mermaid
flowchart TD
    S{"Wat lukt niet?"}
    S -- "de pagina opent niet" --> A["Opstarten en inloggen"]
    S -- "cijfers ontbreken" --> B["Proxmox lezen"]
    S -- "geen knop Assistent<br/>of geen voorstel" --> C["AI en formulier"]
    S -- "goedgekeurd,<br/>maar het mislukt" --> D["Uitvoeren"]
    S -- "de machine bestaat,<br/>maar doet niet wat ze moet" --> E["In de machine"]
```

## Opstarten en inloggen

```mermaid
flowchart TD
    A{"docker compose ps:<br/>staat monitor op healthy?"}
    A -- nee --> L["Lees het logboek: het noemt<br/>de instelling die niet klopt"]
    A -- ja --> B{"Zie je een pagina?"}
    B -- "404 page not found" --> W["Wacht een halve minuut"]
    B -- "niets" --> N["Klopt MONITOR_HOST?<br/>Staat de SSH-tunnel open?"]
    B -- "'geen toegang' na inloggen" --> G["Zit de gebruiker in<br/>monitor-admin of monitor-viewer?"]
```

### Bij het installeren

| Wat je ziet | Oplossing |
|---|---|
| `docker run` geeft in een LXC een fout over rechten | Zet **nesting** en **keyctl** aan en herstart de container |
| De browser toont niets op `monitor.localhost:8080` | Staat de SSH-tunnel nog open? Gebruik precies dit adres |
| SSH meldt *REMOTE HOST IDENTIFICATION HAS CHANGED* | Vergelijk de vingerafdruk. Klopt die, wis dan de oude met `ssh-keygen -R <adres>` |
| Zonder login opent het adres op een ander toestel niets | Zo bedoeld, zie [inloggen](installatie.md#8-inloggen-en-https) |
| *404 page not found* | De monitor start nog; wacht een halve minuut |
| De monitor start niet na een wijziging in `.env` | Het logboek noemt de instelling die ontbreekt of niet klopt |
| *Verbinding testen* meldt een certificaatfout | Plak het hele CA-bestand en gebruik de naam of het IP van de Proxmox zelf |
| De locatie is leeg of toont weinig | Staat **PVEAuditor** op `/`, en is *Privilege Separation* uit? |
| Na inloggen "geen toegang" | Zit de gebruiker in `monitor-admin` of `monitor-viewer`? |
| Geen knop **Assistent** of **Voorstellen** | Kijk op **Instellingen → Overzicht** wat uit staat, en of je beheerder bent. Na het instellen van een model: herlaad de pagina |
| Op de tv is alles te groot of valt het buiten beeld | Zet de browser op desktopmodus, zie [schermen](functies.md#welke-browser-op-de-tv) |
| De tv toont weer een code | Er is een nieuwe link gemaakt of het scherm is verwijderd. Koppel opnieuw |
| Er komt geen mail | **Instellingen → E-mail en webhook** toont de laatste fout |

## Proxmox lezen

| Wat je ziet | Oplossing |
|---|---|
| De locatie is leeg of toont weinig | Staat **PVEAuditor** op `/`, voor de gebruiker én zonder *Privilege Separation*? |
| *Verbinding testen* meldt een certificaatfout | Plak het hele CA-bestand en gebruik de naam of het IP van Proxmox zelf |
| *Dit staat op deze locatie uit* | Zet in `agent.env` de genoemde regel op `on` en start de agent opnieuw |
| De locatie staat niet in de keuzelijst van het formulier | De agent luistert niet: draait hij, staat `ACTIONS_TOKEN_ID` erin en is hij bijgewerkt? |
| Een locatie met agent is "stil" | Draait de agent? `docker compose -f docker-compose.agent.yml logs` op die machine |

## AI en formulier

```mermaid
flowchart TD
    A{"Staat de knop Assistent er?"}
    A -- nee --> B["Instellingen → Overzicht toont wat uit staat.<br/>Ben je beheerder? Herlaad de pagina."]
    A -- ja --> C{"Komt er een kaart?"}
    C -- "'Past niet'" --> R["Te weinig geheugen of schijf.<br/>Zet machines uit of kies kleiner"]
    C -- "'Afgekeurd door de controle'" --> V["Lees de reden. Pas het formulier aan,<br/>of je eigen regels onder Instellingen → AI"]
    C -- "'HTTP 403'" --> P["Een recht ontbreekt in Proxmox,<br/>zie de checklist"]
    C -- ja --> O["Keur goed"]
```

| Wat je ziet | Oplossing |
|---|---|
| Geen vinkje **Automatisch installeren** | `INSTALL_URL` staat niet in `server/.env`, de monitor is niet herstart, of de [naam van de ISO](machines.md#automatisch-installeren) wordt niet herkend |
| Een ISO of beeld staat niet in de lijst | Staat het op de opslag `local` (of `ACTIONS_IMAGE_STORAGE`)? Open het formulier opnieuw |
| *Pakketten en scripts staan uit* | `ACTIONS_SCRIPTS=on`, en voor een VM ook `ACTIONS_VM_SNIPPET` |
| Geen vinkje **De AI installeert** | `ACTIONS_SCREEN_MODEL` staat leeg, er is geen AI-server, of deze ISO installeert al automatisch |
| De AI installeert niet, de melding noemt **vision** | Kies bij `ACTIONS_SCREEN_MODEL` een model dat beelden kan lezen |
| Geen vinkje **Oefening met bewuste fouten** | `ACTIONS_EXERCISES=on` in `server/.env`, monitor herstarten, en kies **Eigen script** |
| De controle keurt een oefening toch af | Lees de reden: wat buiten de nieuwe machine raakt, blijft afgekeurd |

## Uitvoeren

| Wat er op de kaart staat | Oorzaak en oplossing |
|---|---|
| *Proxmox weigerde: de monitor mist het recht ...* | Geef dat recht aan de rol, de opslag of de brug die de melding noemt. Zie [proxmox-rechten.md](proxmox-rechten.md) |
| *Proxmox weigerde de sleutel van de monitor* | Het token in `ACTIONS_TOKEN_*` klopt niet of is ingetrokken |
| *Het adres ... is al van ...* | Kies een ander eerste adres, [buiten het DHCP-bereik](machines.md#een-vast-adres-geven) |
| Een machine met vast adres heeft geen netwerk | Kloppen de gateway, de `/24` en het VLAN bij elkaar? |
| Een netwerk dat soms wegvalt bij een vast adres | Een ander toestel heeft hetzelfde adres: het ligt in het DHCP-bereik |
| *De container kreeg geen netwerkadres* | Geen DHCP op dat netwerk of VLAN, of de brug staat niet op **VLAN aware** |
| *De VM gaf geen netwerkadres door* | De guest agent kwam er niet: controleer `ACTIONS_VM_SNIPPET` en of de VM bij de eerste start op internet kan |
| *De VM is verwijderd of uitgezet terwijl de monitor erop wachtte* | Klopt als jij of iemand anders dat deed. Zo niet: kijk in Proxmox onder **Tasks** waarom de VM stopte (bijvoorbeeld te weinig geheugen) |
| Een installatiescript stopt na 30 minuten | Minder pakketten tegelijk, of snellere schijven. Maak je er meerdere tegelijk, verlaag dat aantal |
| De AI installeerde, maar het script draaide niet | Er stond geen terminal voor, dus typte de monitor niets. Kijk in de console wat er open staat; het logboek toont per stap wat de AI zag (`docker compose logs monitor \| grep Stap`) |
| *... is geïnstalleerd, maar het inrichten lukte niet* | Bereikt de monitor de VM op poort 22 (VLAN, firewall)? Lees anders de uitvoer op de kaart: daar staat de opdracht die stopte |
| Alles gaat traag sinds **tegelijk aanmaken** verhoogd is | De schijven kunnen het niet aan: zet het terug op 1 of 2 |
| *De monitor is herstart terwijl dit liep* | Kijk in Proxmox wat er al bestaat. Werk de monitor niet bij terwijl een voorstel loopt |
| *Het VLAN is aangepast, de vlan-tag niet* | Geef de rol het recht `VM.Config.Options` |

## Automatisch installeren

Zegt de kaart *De installer haalde haar antwoorden niet op*, dan kon de VM de monitor niet bereiken of kwamen de
toetsen niet aan. Een eigen installer die niet verschijnt of blijft hangen: zie [installers.md](installers.md#problemen).

Open de **Console** van de VM en kijk wat er staat.

```mermaid
flowchart TD
    A{"Wat toont de console?"}
    A -- "het taalscherm<br/>of opstartmenu" --> T["De toetsen kwamen niet aan:<br/>verwijder de VM en probeer opnieuw"]
    A -- "grub> met een foutmelding" --> G["De ISO past niet bij de installer:<br/>kijk de bestandsnaam na"]
    A -- "kernel panic, of meteen<br/>herstarten (Rocky 10)" --> V["Processor te oud voor versie 10:<br/>gebruik versie 9"]
    A -- "Debian stelt een vraag<br/>(blauw scherm)" --> Q["Geen internet, of een antwoord<br/>ontbreekt: noteer de vraag"]
    A -- "cloud-init-network blijft lopen,<br/>of Fedora/Rocky vraagt om keuzes" --> U["De VM bereikt INSTALL_URL niet:<br/>adres, poort 8099, VLAN, firewall"]
    A -- "installatieregels lopen voorbij" --> W["Alles goed. Een kwartier is normaal,<br/>op harde schijven langer"]
```

Of de poort bereikbaar is, controleer je vanaf een toestel in hetzelfde netwerk, terwijl een installatie loopt:

```sh
curl -i http://<adres-van-de-monitor>:8099/x
```

Een antwoord `404 Not Found` is goed: de poort is bereikbaar. De monitor begint pas te luisteren bij de eerste
automatische installatie na een herstart; daarvoor krijg je geen antwoord.

## In de machine

| Wat je ziet | Oplossing |
|---|---|
| Er komen andere letters dan je typt | De machine staat op qwerty. Op een desktop: **Settings → Keyboard → Layout**. Of in Proxmox: `qm guest exec <nummer> -- sh -c 'sed -i s/^XKBLAYOUT=.*/XKBLAYOUT=be/ /etc/default/keyboard'` en herstart de VM |
| De klok loopt een of twee uur achter | `sudo timedatectl set-timezone Europe/Brussels` |
| Zelf geïnstalleerde Ubuntu gebruikt maar de helft van de schijf | `sudo lvextend -r -l +100%FREE /dev/ubuntu-vg/ubuntu-lv` |
| **Console openen** toont niets | Meld je aan in Proxmox; het adres van Proxmox moet vanaf je toestel bereikbaar zijn (thuis of VPN) |

## Overige

| Wat je ziet | Oplossing |
|---|---|
| Er komt geen mail | **Instellingen → E-mail en webhook** toont de laatste fout |
| De tv toont weer een code | Er is een nieuwe link gemaakt of het scherm is verwijderd. Koppel opnieuw |
| Op de tv valt alles buiten beeld | Zet de browser op desktopmodus |
