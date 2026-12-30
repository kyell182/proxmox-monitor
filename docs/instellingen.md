# Alle instellingen

Na een wijziging: `docker compose up -d`. Veel kan ook in de browser, onder **Instellingen**; het tabblad
**Overzicht** toont wat aan staat en hoe je de rest aanzet.

| Waar | Wat erin staat | Geldt |
|---|---|---|
| `.env` | adres, login-adres, opstelling | na `docker compose up -d` |
| `server/.env` | geheimen en functies | na `docker compose up -d` |
| **Instellingen** in de browser | verbindingen, meldingen, mail, AI-model, schermen | meteen |
| Proxmox | tokens, rechten, tags | binnen enkele minuten |
| `agent.env` | een agent, zie [agent.md](agent.md) | na een herstart van de agent |

Staat `PUBLIC_URL` of `OIDC_ISSUER` in beide bestanden, dan wint bij Docker `.env`.

## `.env`

| Naam | Betekenis |
|---|---|
| `COMPOSE_FILE` | Welke compose-bestanden samen de opstelling vormen |
| `MONITOR_HOST` | Hostnaam waarop Traefik de monitor aanbiedt |
| `AUTH_HOST` | Alleen voor een test met Authentik op dezelfde machine |
| `PUBLIC_URL` | Volledig adres in de browser |
| `OIDC_ISSUER` | Adres van de login; leeg = geen login |
| `PROXMOX_CA_NAME` | Bestandsnaam van het CA-certificaat in `server/certs/` |
| `TRAEFIK_NETWORK`, `TRAEFIK_ENTRYPOINT`, `TRAEFIK_CERTRESOLVER` | Voor een Traefik die al draait |

## `server/.env`

| Naam | Betekenis | Standaard |
|---|---|---|
| `SOURCE` | `none`, `proxmox` (de `PROXMOX_`-waarden) of `demo` | `demo` |
| `REFRESH_SECONDS` | Hoe vaak de stand gelezen wordt | 5 |
| `PROXMOX_URL`, `PROXMOX_TOKEN_ID`, `PROXMOX_TOKEN_SECRET`, `PROXMOX_SITE_ID`, `PROXMOX_SITE_NAME` | Een verbinding uit dit bestand, in plaats van uit de browser | |
| `PROXMOX_ALWAYS_ON_TAG` | Tag voor "moet altijd draaien" | `always-on` |
| `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET` | Van Authentik | |
| `OIDC_ADMIN_GROUP`, `OIDC_VIEWER_GROUP` | Namen van de groepen | `monitor-admin`, `monitor-viewer` |
| `SESSION_SECRET` | Ondertekent de sessie, minstens 32 tekens | |
| `READ_KEY` | Zet `/mcp` en lezen door programma's aan, minstens 32 tekens | uit |
| `AI_URL`, `AI_MODEL`, `AI_KEY` | De assistent; kan ook in de browser | uit |
| `REVIEW_MODEL`, `REVIEW_URL`, `REVIEW_KEY` | De [tweede AI](opdrachten.md#controle-door-een-tweede-ai-mag-hoeft-niet) die voorstellen controleert; kan ook in de browser. URL en sleutel leeg: die van `AI_URL` | uit |
| `REVIEW_MAX_ATTEMPTS` | Hoe vaak die mag afkeuren voor de AI moet stoppen, 1 tot 10; gaat voor op de browser | 3 |
| `ACTIONS_TOKEN_ID`, `ACTIONS_TOKEN_SECRET` | Tweede token; zet AI-opdrachten aan | uit |
| `ACTIONS_PROXMOX_URL`, `ACTIONS_CA_FILE` | Alleen als ze afwijken van de `PROXMOX_`-waarden | |
| `ACTIONS_POOL`, `ACTIONS_STORAGE`, `ACTIONS_TEMPLATE_STORAGE`, `ACTIONS_BRIDGE` | Waar nieuwe machines komen | `ai`, `local-lvm`, `local`, `vmbr0` |
| `ACTIONS_VM_SNIPPET`, `ACTIONS_IMAGE_STORAGE` | [Nieuwe VM's uit een cloud-image](machines.md#nieuwe-vms-uit-een-cloud-image-mag-hoeft-niet): het bestand voor de guest agent en de opslag met beelden | geen scripts in VM's, `local` |
| `ACTIONS_BACKUP_STORAGE` | Opslag voor voorgestelde back-ups | geen back-ups |
| `INSTALL_URL` | Adres waarop een nieuwe VM de monitor bereikt, voor [automatisch installeren](machines.md#automatisch-installeren); vraagt ook `docker-compose.install.yml` | uit |
| `ACTIONS_MAX_MACHINES`, `ACTIONS_MAX_MEMORY_GB`, `ACTIONS_MAX_CORES`, `ACTIONS_MAX_DISK_GB`, `ACTIONS_MAX_PARALLEL` | [Grenzen](opdrachten.md#grenzen-en-controle-op-ruimte) per voorstel en machine, en hoeveel machines tegelijk; gaan voor op de browser | 20, 8, 4, 64, 1 |
| `ACTIONS_VLANS` | VLAN's die een AI mag kiezen, `0` voor geen VLAN; gaat voor op de browser | leeg |
| `ACTIONS_SCRIPTS` | `on` laat scripts voorstellen | uit |
| `ACTIONS_SCREEN_MODEL` | Experimenteel: een **model met vision** dat [vanaf een ISO installeert](machines.md#de-ai-laten-installeren-experimenteel) door het scherm te bedienen. Leeg = uit | leeg |
| `ACTIONS_EXERCISES` | Voor opleidingen en trainingen: `on` laat in het formulier [oefeningen met bewuste fouten](machines.md#oefeningen-met-bewuste-fouten-voor-opleidingen) toe | uit |
| `ACTIONS_SITE_ID` | Alleen als meer locaties dezelfde servernamen hebben | |

`DATA_DIR` en `ENCRYPTION_KEY_FILE` zet Docker zelf.
