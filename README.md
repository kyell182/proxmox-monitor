# Proxmox Monitor

A web page that keeps an eye on Proxmox servers at several places: at home, at school and at customers.
It shows what is running, warns when something is wrong and mails the right person.

The interface is in Dutch. The monitor **only reads** from Proxmox and never changes anything there.

![The overview with three locations and what needs attention](docs/screenshots/overview.png)

*All screenshots show invented locations and figures.*

## What it does

- **Overview** of every location: servers, storage, VMs and containers, with live figures and history graphs.
- **Points of attention**: a server that is down, a failing disk, a degraded ZFS pool, a full storage,
  a missing backup, an expiring certificate.
- **Map** of each location: which guest hangs on which bridge and VLAN, how much traffic there is,
  and optionally who talks to whom.
- **Hardware**: disks with their SMART figures, ZFS pools, backup jobs and failed tasks.
- **E-mail alerts** with rules you make yourself.
- **Screens** for a tv or a second monitor, each with its own link and its own panels.
- **Login** through Authentik (or another OpenID Connect provider), with an administrator and a viewer role.

## How it fits together

```mermaid
flowchart LR
    subgraph near["Network the monitor can reach"]
        P1[("Proxmox<br/>cluster or server")]
    end
    subgraph far["Another network: school, customer"]
        P2[("Proxmox")] --- A["Agent"]
    end
    subgraph monitor["Monitor (one container)"]
        S["Server<br/>FastAPI"] --- DB[("SQLite<br/>secrets encrypted")]
    end
    P1 -- "API, read only" --> S
    A -- "HTTPS, outbound only" --> S
    S -- "live updates" --> B["Browser"]
    S -- "screen link" --> TV["Tv or monitor"]
    S -- "SMTP" --> M["E-mail"]
    L["Authentik"] -. "login" .- S
```

A server on the internet cannot reach into a private network. For those places a small **agent** runs
inside the network and sends the figures out. Nothing has to be opened in its firewall, and the Proxmox
token never leaves that network. See [docs/agent.md](docs/agent.md) (Dutch).

## A closer look

### Map

![Map of a school with two servers, VLANs and traffic between guests](docs/screenshots/map.png)

Hover over a box for its details. Lines show traffic and VLAN. The purple arcs show which guests talk to
each other, which needs the optional [flow collector](docs/agent.md) on the Proxmox host.

### Hardware

A disk is judged more strictly than its own SMART verdict: unreadable blocks count, even when it still
says `PASSED`.

<img src="docs/screenshots/hardware.png" alt="Disks, pools, backups and server facts of one location" width="640">

### Screens

Every screen gets its own link and shows only what you chose for it, without login, menu or buttons.
Making a new link ends the old one.

![A tv screen with the locations and their servers](docs/screenshots/tv-screen.png)

## E-mail alerts

A rule says **what** is mailed, for **which locations**, to **whom** and **after how long**.

<img src="docs/screenshots/alert-rules.png" alt="Two alert rules, one of them limited to a tag" width="640">

<img src="docs/screenshots/email.png" alt="An e-mail with a serious problem, a warning and a solved one" width="420">

A problem is mailed once. Restarts and short hiccups stay quiet:

```mermaid
stateDiagram-v2
    [*] --> Waiting: problem appears
    Waiting --> [*]: gone before the delay ends
    Waiting --> Mailed: still there after the delay
    Mailed --> Clearing: problem gone
    Clearing --> Mailed: back again
    Clearing --> [*]: gone for 5 minutes, "solved" is mailed
```

A location that stops reporting does not count its problems as solved. A mail that cannot be sent is
tried again after 5 minutes.

Any SMTP server works (STARTTLS or TLS). With Gmail you need an *app password*. Outlook.com and many
Microsoft 365 mailboxes no longer accept a plain password, so they can receive the alerts but not send them.

### Tags in Proxmox

The monitor reads these tags; you set them in Proxmox itself.

| Tag | Effect |
|---|---|
| `always-on` | This guest must always run; being off is a serious problem. |
| `no-alerts` | This guest never gives a point of attention. |
| `no-backup` | This guest does not have to be in a backup job. |
| any other, such as `class-3a` | A rule can be limited to guests with this tag. |

A rule can also mail **every** guest that goes off. Guests that were already off are not mailed.

## Try it

The demo runs on invented data and without login.

### With Docker

```sh
cp .env.example .env
cp server/.env.example server/.env
```

In **both** files leave `OIDC_ISSUER=` empty, and keep `SOURCE=demo` in `server/.env`. Then:

```sh
docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build
```

Open <http://monitor.localhost>.

### Without Docker

Needs Python 3.14 and Node 24.

```sh
# server, in server/ (on Linux and macOS use .venv/bin/python)
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:create_app_from_environment --factory --port 8000 --timeout-graceful-shutdown 3

# web page, in web/
npm install
npm run dev          # http://localhost:5174
```

## Use it for real

1. **In Proxmox**, make an API token with the role `PVEAuditor` on `/`, for the user and for the token.
2. **In the monitor**, open *Instellingen* and add the connection with the CA certificate of that Proxmox.
   Certificate checking cannot be switched off.
3. For a network the monitor cannot reach, make an agent token there and start the
   [agent](docs/agent.md).
4. To put it behind an existing Traefik and Authentik, follow [docs/beheerder.md](docs/beheerder.md) (Dutch).

> Without `OIDC_ISSUER` there is no login and everyone who can open the page is administrator.
> That is meant for testing on your own machine only.

## Security

- Proxmox is only read. The token cannot change anything.
- Secrets typed in the browser are stored encrypted, with a key in a separate volume, and are never shown
  again. **Back up both volumes.**
- Agents and screens use their own tokens, of which only a hash is kept. An agent token can only report
  for its own location; a screen token can only look.
- Secrets belong in `.env` files, which are not part of git.

## Development

| Folder | What |
|---|---|
| `server/` | FastAPI app, one package per feature, and the agent (`python -m agent`) |
| `web/` | React and TypeScript (Vite) |
| `host/` | The flow collector for a Proxmox host, standard library only |
| `docs/` | Guides and screenshots |

```sh
# in server/
.venv\Scripts\python -m pytest

# in web/
npm test
npm run lint
npm run build
```

## Not available

- Temperature of processor and fans, and pending updates: the read-only token cannot see them.
- How full the disk **inside** a VM is: Proxmox does not know that reliably. Storage of the server is shown.
