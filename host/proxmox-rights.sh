#!/bin/sh
# Maakt in Proxmox de gebruikers, tokens, rollen, pool en rechten voor Proxmox Monitor.
# Uitvoeren als root op een node: sh proxmox-rights.sh [lezen|alles]
# Uitleg: docs/proxmox-rechten.md. Opnieuw uitvoeren mag; er wordt nooit iets verwijderd.
set -eu

# Alles hieronder is aan te passen door de naam ervoor te zetten, bv. STORAGE="local-lvm ssd" sh ...
STORAGE="${STORAGE:-local-lvm}"               # schijven van nieuwe machines; meer dan een mag
TEMPLATE_STORAGE="${TEMPLATE_STORAGE:-local}" # sjablonen, ISO's en cloud-images; meer dan een mag
BACKUP_STORAGE="${BACKUP_STORAGE:-}"          # leeg: geen back-ups laten starten
NETWORK="${NETWORK:-/sdn/zones/localnetwork}" # alle bruggen; een brug: /sdn/zones/localnetwork/vmbr1
POOL="${POOL:-ai}"
MANAGE="${MANAGE:-}"                          # nummers van bestaande machines, bv. "103 105"
INSTALL="${INSTALL:-ja}"                      # nee: geen rechten voor cloud-images, ISO's en de console
DRY="${DRY:-}"                                # ja: alleen tonen wat er zou gebeuren

READER="${READER:-monitor@pve}"
READER_TOKEN="${READER_TOKEN:-web}"
ACTOR="${ACTOR:-ai-actions@pve}"
ACTIONS_TOKEN="${ACTIONS_TOKEN:-monitor}"     # op een agentlocatie: agent
ROLE="${ROLE:-AiMachines}"
OPERATE_ROLE="${OPERATE_ROLE:-AiOperate}"

BASE_PRIVS="${BASE_PRIVS:-VM.Allocate VM.Clone VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory \
VM.Config.Disk VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup Pool.Audit}"
# Voor cloud-images, ISO's en automatisch installeren.
INSTALL_PRIVS="${INSTALL_PRIVS:-VM.Config.Cloudinit VM.Config.CDROM VM.Config.HWType VM.Console}"
# Voor bestaande machines: zonder aanmaken en verwijderen.
OPERATE_PRIVS="${OPERATE_PRIVS:-VM.Audit VM.PowerMgmt VM.Config.CPU VM.Config.Memory VM.Config.Disk \
VM.Config.Network VM.Config.Options VM.Snapshot VM.Backup}"

say() { printf '\n== %s\n' "$1"; }
stop() { printf 'Gestopt: %s\n' "$1" >&2; exit 1; }

# Alles wat iets verandert gaat hierlangs, zodat DRY=ja niets doet.
change() {
  if [ "$DRY" = ja ]; then
    echo "zou uitvoeren: pveum $*"
  else
    pveum "$@"
  fi
}

# Staat er in de lijst van `pveum ...` al iets met deze sleutel en waarde?
listed() {
  key="$1" value="$2"
  shift 2
  pveum "$@" --output-format json | grep -Eq "\"$key\" *: *\"$value\""
}

add_user() {
  listed userid "$1" user list || change user add "$1"
}

set_role() {
  if listed roleid "$1" role list; then
    change role modify "$1" --privs "$2" --append 1
  else
    change role add "$1" --privs "$2"
  fi
}

allow() { change acl modify "$1" --users "$2" --roles "$3"; }

# Ruimte gebruiken op elk van de opgegeven opslagen.
allow_storage() {
  for name in "$@"; do
    allow "/storage/$name" "$ACTOR" PVEDatastoreUser
  done
}

add_token() {
  if listed tokenid "$2" user token list "$1"; then
    echo "Token $1!$2 bestaat al; het geheim wordt niet opnieuw getoond."
  else
    [ "$DRY" = ja ] || echo "Bewaar het geheim van $1!$2 nu: Proxmox toont het maar één keer."
    change user token add "$1" "$2" --privsep 0
  fi
}

check_storage() {
  for name in "$@"; do
    pvesm status --storage "$name" >/dev/null 2>&1 || stop "de opslag '$name' bestaat niet (zie: pvesm status)."
  done
}

# Het recht om de guest agent te vragen heet in Proxmox 8 anders.
agent_privilege() {
  case "$(pveversion)" in
    pve-manager/8.*) echo VM.Monitor ;;
    *) echo VM.GuestAgent.Audit ;;
  esac
}

setup_reader() {
  say "Meekijken: $READER, alleen lezen"
  add_user "$READER"
  allow / "$READER" PVEAuditor
  add_token "$READER" "$READER_TOKEN"
}

setup_actions() {
  say "AI-opdrachten: $ACTOR, alleen in de pool '$POOL'"
  listed poolid "$POOL" pool list || change pool add "$POOL"
  privileges="$BASE_PRIVS"
  [ "$INSTALL" = nee ] || privileges="$privileges $INSTALL_PRIVS $(agent_privilege)"
  set_role "$ROLE" "$privileges"
  add_user "$ACTOR"
  allow "/pool/$POOL" "$ACTOR" "$ROLE"
  # shellcheck disable=SC2086 # meer dan een opslag staat met spaties ertussen
  allow_storage $STORAGE $TEMPLATE_STORAGE $BACKUP_STORAGE
  for path in $NETWORK; do
    allow "$path" "$ACTOR" PVESDNUser
  done
  allow /nodes "$ACTOR" PVEAuditor
  add_token "$ACTOR" "$ACTIONS_TOKEN"
}

setup_existing_machines() {
  [ -n "$MANAGE" ] || return 0
  say "Bestaande machines die de AI mag beheren: $MANAGE"
  set_role "$OPERATE_ROLE" "$OPERATE_PRIVS"
  for number in $MANAGE; do
    allow "/vms/$number" "$ACTOR" "$OPERATE_ROLE"
  done
}

command -v pveum >/dev/null 2>&1 || stop "pveum niet gevonden: voer dit uit op de Proxmox-server zelf."
case "${1:-}" in
  lezen) setup_reader ;;
  alles)
    # shellcheck disable=SC2086
    check_storage $STORAGE $TEMPLATE_STORAGE $BACKUP_STORAGE
    setup_reader
    setup_actions
    setup_existing_machines
    ;;
  *) stop "kies 'lezen' (alleen meekijken) of 'alles' (ook AI-opdrachten)." ;;
esac

say "Klaar. Het certificaat voor de monitor:"
cat /etc/pve/pve-root-ca.pem
