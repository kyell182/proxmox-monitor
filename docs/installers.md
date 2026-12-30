# Eigen installers

De monitor kan een VM vanzelf laten installeren vanaf een ISO. Welke ISO's dat kunnen, staat in mappen: één map
per installer. De meegeleverde (Ubuntu Server, Debian netinst, Fedora Server, Rocky en AlmaLinux 9 en 10) staan in
`server/actions/install/builtin/`. Een eigen installer komt in de map `installers/`, zonder iets te programmeren.

> **Let op:** wat in zo'n map staat, draait als **root** in elke nieuwe VM die ermee gemaakt wordt. Daarom kan het
> alleen op de server zelf aangepast worden: niet in de browser en niet door een AI. Gebruik geen bestanden die je
> niet gelezen en begrepen hebt.

## Zo werkt het

```mermaid
sequenceDiagram
    participant M as Monitor
    participant V as Nieuwe VM
    M->>V: start van de ISO
    M->>V: typt de regels uit `boot` in het opstartmenu
    V->>M: haalt het bestand uit `answers` op (poort 8099)
    V->>V: installeert zichzelf
```

De monitor herkent de ISO aan de **bestandsnaam**. De installer in de VM leest de antwoorden en vraagt niets meer.
Er is geen PXE-server nodig. Wel moet automatisch installeren aan staan (`INSTALL_URL`, zie
[opdrachten.md](opdrachten.md)).

## Een voorbeeld

Een installer is een map met twee bestanden. Dit is het meegeleverde voorbeeld voor CentOS Stream 10, niet op een
echte server geprobeerd.

```
installers/
  _voorbeeld-centos-stream/
    installer.toml     wanneer deze installer past en wat er getypt wordt
    ks.cfg             de antwoorden voor het installatieprogramma
```

### installer.toml

```toml
# Voorbeeld, niet op een echte server geprobeerd. Kopieer de map, haal het `_` uit de naam en pas aan.
# Uitleg: docs/installers.md.
label = "CentOS Stream 10"
pattern = 'centos-stream-10'
one_of = ["dvd"]
answers = "ks.cfg"
boot = ["c", "linux /images/pxeboot/vmlinuz inst.stage2=cdrom inst.ks={{url}}ks.cfg\n", "initrd /images/pxeboot/initrd.img\n", "boot\n"]
warning = "Versie 10 vraagt een processor van het niveau x86-64-v3; op een oudere server start de VM niet. De guest agent komt van het internet: de VM moet de pakketbronnen kunnen bereiken."
# From version 10 the system needs a newer processor than Proxmox gives a VM by default.
processor = "x86-64-v3"
[blocks]
network_dhcp = "network --activate --device=link --hostname={{hostname}} --bootproto=dhcp"
network_static = "network --activate --device=link --hostname={{hostname}} --bootproto=static --ip={{ip}} --netmask={{netmask}} --gateway={{gateway}} --nameserver={{dns}}"
key = '''
mkdir -p -m 700 /root/.ssh
echo '{{public_key}}' >> /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys
restorecon -R /root/.ssh'''
```

| Regel | Wat ze doet |
|---|---|
| `pattern`, `one_of` | past bij een bestandsnaam met `centos-stream-10` en `dvd` |
| `answers` | het bestand dat de VM ophaalt |
| `boot` | wat de monitor in het opstartmenu typt; `{{url}}ks.cfg` wijst naar de antwoorden |
| `[blocks]` | stukken voor DHCP, een vast adres en de sleutel voor een script |

### ks.cfg

```
cdrom
text
lang en_US.UTF-8
keyboard --xlayouts={{keyboard}}
timezone {{time_zone}} --utc
{{network}}
# Without a root password the first user gets sudo through the group wheel.
rootpw --lock
user --name={{username}} --password={{password_hash}} --iscrypted --groups=wheel
zerombr
ignoredisk --only-use=sda
clearpart --all --initlabel
autopart --type=lvm
reboot
%packages
@^minimal-environment
openssh-server
%end
%post
# The guest agent tells the monitor the address once the system runs; a minimal ISO does not carry it.
dnf install -y qemu-guest-agent
systemctl enable qemu-guest-agent sshd
{{key}}
%end
```

| Regel | Wat ze doet |
|---|---|
| `{{keyboard}}`, `{{time_zone}}` | komen uit het formulier en van de locatie |
| `{{network}}` | wordt `network_dhcp` of `network_static` |
| `{{username}}`, `{{password_hash}}` | ingevuld bij het goedkeuren; het wachtwoord staat er alleen versleuteld in |
| `clearpart --all` | wist de hele eerste schijf van de nieuwe VM |
| `{{key}}` | zet de sleutel van de monitor klaar als er een script volgt |

Een ander systeem gebruikt een ander antwoordbestand (Debian `preseed.cfg`, Ubuntu `user-data`). De meegeleverde
installers in [server/actions/install/builtin/](../server/actions/install/builtin/) zijn daarvan een voorbeeld.

## Een installer toevoegen

1. Kopieer het voorbeeld en haal de `_` uit de naam (mappen met `_` worden overgeslagen):

   ```sh
   cp -r installers/_voorbeeld-centos-stream installers/centos-stream-10
   ```

2. Pas `installer.toml` en `ks.cfg` aan.
3. Herstart de monitor: `docker compose restart monitor` (bij een agent: de dienst `agent`).
4. Kijk in het logboek of er iets mis is: `docker compose logs monitor | grep -i installer`.
5. Maak één proef-VM en volg de installatie in de console.

Staat de map `installers/` nog niet in de container, werk die dan eenmaal bij met
`docker compose up -d --build`.

Het voorbeeld is niet op een echte server geprobeerd.

## Wat in `installer.toml` staat

| Sleutel | Nodig | Betekenis |
|---|---|---|
| `label` | ja | Naam op de voorstelkaart en in de voortgang |
| `contains` | `contains` of `pattern` | Woorden die allemaal in de bestandsnaam moeten staan |
| `pattern` | `contains` of `pattern` | Reguliere expressie voor de bestandsnaam |
| `one_of` | nee | Minstens één van deze woorden moet in de naam staan |
| `boot` | ja | Regels die in het opstartmenu getypt worden |
| `answers` | ja | Het bestand dat de installer zeker ophaalt |
| `warning` | nee | Waarschuwing op de voorstelkaart |
| `first_start` | nee | `cloud-init` als een script via cloud-init bij de eerste start draait (Ubuntu) |
| `processor` | nee | Processortype, als het standaardtype niet volstaat (bv. `x86-64-v3`) |
| `[blocks]` | nee | Stukken die alleen soms meedoen |

De naam wordt in kleine letters vergeleken. Voor `Rocky-9-latest-x86_64-minimal.iso` past dus
`contains = ["rocky-9"]`. Passen er twee installers, dan gaat een eigen map voor een meegeleverde. Zo kun je een
meegeleverde vervangen: kopieer haar map uit `builtin/` naar `installers/` en pas de kopie aan.

### De regels voor het opstartmenu

Elke regel wordt toets per toets getypt. `\n` is Enter en `\u001b` is Escape. Hoofdletters en `_` kunnen niet
getypt worden. Welke toets het menu bewerkt, verschilt per systeem: probeer het eerst met de hand in de console
en neem dan precies die toetsen over. `{{url}}` is het geheime adres van de antwoorden, met een `/` op het einde.

## Invulplekken

Deze kunnen in `boot` en in elk bestand van de map staan:

| Plek | Voorbeeld | Komt van |
|---|---|---|
| `{{hostname}}` | `les-01` | de naam van de machine |
| `{{username}}` | `jan` | ingevuld bij het goedkeuren |
| `{{password_hash}}` | `$6$...` | het wachtwoord, versleuteld |
| `{{keyboard}}` | `be` | het formulier |
| `{{time_zone}}` | `Europe/Brussels` | de locatie |
| `{{public_key}}` | `ssh-ed25519 ...` | de sleutel voor een script achteraf (soms leeg) |
| `{{network}}` | zie `[blocks]` | vast adres of DHCP |
| `{{key}}` | zie `[blocks]` | alleen als er een sleutel is |

`[blocks]` heeft drie stukken: `network_dhcp`, `network_static` en `key`. In `network_static` kun je ook
`{{address}}` (`192.168.0.50/24`), `{{ip}}`, `{{netmask}}`, `{{prefix}}`, `{{gateway}}` en `{{dns}}` gebruiken.

```toml
[blocks]
network_dhcp = "network --bootproto=dhcp"
network_static = "network --bootproto=static --ip={{ip}} --netmask={{netmask}} --gateway={{gateway}}"
key = "echo '{{public_key}}' >> /root/.ssh/authorized_keys"
```

Zonder het blok `key` kan er geen script na de installatie draaien, en zonder `network_static` krijgt de VM geen
vast adres. Zet dus altijd alle drie, tenzij je weet dat het niet nodig is.

Een waarde met een aanhalingsteken, een backslash of een nieuwe regel wordt geweigerd, zodat niemand via een
naam een extra opdracht in de bestanden kan zetten.

## Een nieuwe versie van een systeem

Meestal blijft de installer werken: `pattern` en `contains` kijken zelden naar de exacte versie. Verandert het
opstartmenu of het formaat van de antwoorden, kopieer dan de map en pas de kopie aan.

## Problemen

| Wat je ziet | Wat je nakijkt |
|---|---|
| Geen vinkje "Automatisch installeren" | Past de bestandsnaam? Staat er een fout in het logboek? Is de monitor herstart? |
| "De installer haalde haar antwoorden niet op" | De regels in `boot`, en of de VM `INSTALL_URL` bereikt |
| De installer stelt toch een vraag | Dat antwoord ontbreekt in het bestand; de console toont welke |
