"""Everything an AI can do, in one place: the assistant, MCP and locations with an agent all read this list.
A new tool is a method of `AiActions` plus an entry here. There is deliberately nothing that approves."""

from dataclasses import dataclass, field
from typing import get_args

from attention.model import Reason

# What a call changes: nothing, a proposal that waits, or a proposal that could destroy something once approved.
READS, PROPOSES, DESTROYS = "reads", "proposes", "destroys"


@dataclass(frozen=True)
class AiTool:
    name: str
    # Of `AiActions`, dotted for its parts.
    method: str
    effect: str
    description: str
    # JSON schema of each argument.
    properties: dict = field(default_factory=dict)
    required: list[str] = field(default_factory=list)
    # Whether a location with an agent offers it too; rules and limits live in the monitor itself.
    remote: bool = True


TEXT, NUMBER, SWITCH = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
MACHINES = {"type": "array", "items": TEXT, "description": "Namen of nummers"}
SHARED = {
    "aantal": {**NUMBER, "description": "Hoeveel machines; de grens staat bij sjablonen"},
    "naam": {**TEXT, "description": "Kleine letters, cijfers en streepjes; bij één machine is dit de naam, bij meer heten ze naam-01, naam-02, ..."},
    "geheugen_mb": NUMBER,
    "processors": NUMBER,
    "starten": SWITCH,
    "tags": {"type": "array", "items": TEXT, "description": "Alleen als de gebruiker tags vraagt. Tags met ai- "
             "(ai-no-delete, ai-protected, ai-no-vlan, ai-scripts, ai-template) kan je geven, nooit weghalen."},
    "eerste_nummer": {**NUMBER, "description": "Alleen als de gebruiker een CT- of VM-nummer vraagt: dat van de eerste; "
                      "de volgende tellen door. Weglaten = vanzelf."},
}
ADDRESS = {
    "vast_ip": {**TEXT, "description": "Alleen als de gebruiker een vast adres vraagt: het eerste, zoals 192.168.0.50/24. "
                "Kies zelf nooit een adres; vraag ernaar, en ook naar de gateway."},
    "gateway": TEXT,
    "dns": {**TEXT, "description": "Mag leeg"},
}


AI_TOOLS = (
    AiTool("sjablonen", "templates", READS,
           "Waarvan machines gemaakt kunnen worden: klaargemaakte sjablonen en besturingssystemen.", {}, []),
    AiTool("stel_kopieen_voor", "propose_copies", PROPOSES,
           "Stelt voor om een klaargemaakt sjabloon te kopiëren. Maakt niets aan.",
           {"sjabloon": TEXT, **SHARED, **ADDRESS}, ["sjabloon", "aantal", "naam"]),
    AiTool("stel_containers_voor", "propose_containers", PROPOSES,
           "Stelt voor om nieuwe containers te maken. Maakt niets aan.",
           {"besturingssysteem": {**TEXT, "description": "Bijvoorbeeld debian-13"}, **SHARED, **ADDRESS, "schijf_gb": NUMBER, "vlan": NUMBER,
            "script": {**TEXT, "description": "Alleen als er iets in de machine ingericht moet worden: bash-script dat na het "
                       "aanmaken als root draait. Niet interactief; op Debian eerst apt-get update."},
            "uitleg": {**TEXT, "description": "In gewone taal wat het script doet."}},
           ["besturingssysteem", "aantal", "naam"]),
    AiTool("stel_vms_voor", "propose_vms", PROPOSES,
           "Stelt voor om nieuwe Linux-VM's te maken uit een beeld (vmBeelden bij sjablonen). Gebruiker "
           "en wachtwoord typt de beheerder bij het goedkeuren; vraag die niet. Maakt niets aan.",
           {"beeld": {**TEXT, "description": "Bijvoorbeeld debian-13"}, **SHARED, **ADDRESS, "schijf_gb": NUMBER, "vlan": NUMBER,
            "script": {**TEXT, "description": "Alleen als er iets geïnstalleerd moet worden: bash-script dat na de eerste "
                       "start als root draait. Niet interactief; op Debian eerst apt-get update."},
            "uitleg": {**TEXT, "description": "In gewone taal wat het script doet."}},
           ["beeld", "aantal", "naam"]),
    AiTool("voorstel_status", "state", READS,
           "Of een voorstel nog wacht, goedgekeurd is en wat er gemaakt is.", {"voorstel_id": TEXT}, ["voorstel_id"]),
    AiTool("beheerbare_machines", "machines", READS,
           "De bestaande machines die de AI mag voorstellen te beheren.", {}, []),
    AiTool("stel_aan_uit_voor", "propose_power", PROPOSES,
           "Stelt voor om bestaande machines te starten, af te sluiten, te herstarten of hard uit te zetten. Doet niets.",
           {"machines": MACHINES,
            "actie": {**TEXT, "enum": ["starten", "afsluiten", "herstarten", "hard_uitzetten"]}}, ["machines", "actie"]),
    AiTool("stel_wijziging_voor", "propose_change", PROPOSES,
           "Stelt voor om geheugen of processors van een bestaande machine te veranderen. Verandert niets.",
           {"machine": TEXT, "geheugen_mb": NUMBER, "processors": NUMBER}, ["machine"]),
    AiTool("stel_verwijderen_voor", "propose_delete", DESTROYS,
           "Stelt voor om containers en VM's te verwijderen die de monitor zelf maakte en die uit staan. Of de "
           "monitor een machine zelf maakte, weet je niet: stel het voor, dat wordt dan nagekeken. Doet niets.",
           {"machines": MACHINES}, ["machines"]),
    AiTool("stel_tags_voor", "propose_tags", PROPOSES,
           "Stelt voor om tags van bestaande machines toe te voegen of weg te halen. Doet niets. "
           "Tags die met ai- beginnen kan je toevoegen als de gebruiker het vraagt, maar nooit weghalen.",
           {"machines": MACHINES, "toevoegen": {"type": "array", "items": TEXT}, "weghalen": {"type": "array", "items": TEXT}},
           ["machines"]),
    AiTool("stel_vlan_voor", "propose_vlan", DESTROYS,
           "Stelt voor om bestaande machines in een ander VLAN te zetten. Alleen de VLAN's uit "
           "beheerbare_machines mogen. Doet niets.",
           {"machines": MACHINES, "vlan": {**NUMBER, "description": "0 = geen VLAN"},
            "netwerkkaart": {**TEXT, "description": "Alleen bij meer kaarten, bv. net1"}}, ["machines", "vlan"]),
    AiTool("stel_momentopname_voor", "propose_snapshot", PROPOSES,
           "Stelt voor om een momentopname (snapshot) van machines te maken, bijvoorbeeld voor een "
           "wijziging. Doet niets.", {"machines": MACHINES, "naam": {**TEXT, "description": "Mag leeg blijven"}}, ["machines"]),
    AiTool("stel_backup_voor", "propose_backup", PROPOSES,
           "Stelt voor om nu een back-up van machines te maken. Doet niets.", {"machines": MACHINES}, ["machines"]),
    AiTool("momentopnames", "snapshots", READS,
           "De momentopnames (snapshots) van een machine.", {"machine": TEXT}, ["machine"]),
    AiTool("stel_schijf_voor", "propose_disk", PROPOSES,
           "Stelt voor om de schijf van een machine groter te maken. Doet niets.",
           {"machine": TEXT, "grootte_gb": {**NUMBER, "description": "De nieuwe totale grootte in GB"}}, ["machine", "grootte_gb"]),
    AiTool("stel_terugzetten_voor", "propose_rollback", DESTROYS,
           "Stelt voor om een machine terug te zetten naar een momentopname. Doet niets.",
           {"machine": TEXT, "momentopname": TEXT}, ["machine", "momentopname"]),
    AiTool("stel_script_voor", "propose_script", DESTROYS,
           "Stelt voor om een bash-script te draaien in een bestaande container met de tag ai-scripts. "
           "Niet interactief; op Debian eerst apt-get update. Doet niets.",
           {"machine": TEXT, "script": TEXT, "uitleg": {**TEXT, "description": "In gewone taal wat het doet."}},
           ["machine", "script"]),
    AiTool("meldregels", "monitor.overview", READS,
           "De meldregels en grenzen van de monitor.", {}, [], remote=False),
    AiTool("stel_meldregel_voor", "monitor.propose_rule", PROPOSES,
           "Stelt een meldregel voor; bestaat de naam al, dan wordt die regel aangepast. E-mailadressen "
           "kies je niet: die komen uit de bestaande regels. Doet niets.",
           {"naam": TEXT, "soorten": {"type": "array", "items": {**TEXT, "enum": list(get_args(Reason))}},
            "locaties": {"type": "array", "items": TEXT}, "tags": {"type": "array", "items": TEXT},
            "na_minuten": NUMBER, "ook_opgelost": SWITCH, "mail": SWITCH, "webhook": SWITCH, "aan": SWITCH},
           ["naam", "soorten"], remote=False),
    AiTool("stel_grenzen_voor", "monitor.propose_thresholds", PROPOSES,
           "Stelt voor vanaf welk percentage geheugen of opslag als vol gemeld wordt. Doet niets.",
           {"geheugen_procent": NUMBER, "opslag_procent": NUMBER}, [], remote=False),
)
BY_METHOD = {tool.method: tool for tool in AI_TOOLS}
TOOL_NAMES = frozenset(tool.name for tool in AI_TOOLS)
