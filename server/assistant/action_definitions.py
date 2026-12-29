"""How the proposing tools are described to the model of the assistant."""

from typing import get_args

from attention.model import Reason

TEXT, NUMBER, SWITCH = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
MACHINES = {"type": "array", "items": TEXT, "description": "Namen of nummers"}
SHARED = {
    "aantal": {**NUMBER, "description": "Hoeveel machines; de grens staat bij sjablonen"},
    "naam": {**TEXT, "description": "Kleine letters, cijfers en streepjes; de machines heten naam-01, naam-02, ..."},
    "geheugen_mb": NUMBER,
    "processors": NUMBER,
    "starten": SWITCH,
}
ADDRESS = {
    "vast_ip": {**TEXT, "description": "Alleen als de gebruiker een vast adres vraagt: het eerste, zoals 192.168.0.50/24. "
                "Kies zelf nooit een adres; vraag ernaar, en ook naar de gateway."},
    "gateway": TEXT,
    "dns": {**TEXT, "description": "Mag leeg"},
}


def _tool(name: str, description: str, properties: dict, required: list[str]) -> dict:
    parameters = {"type": "object", "properties": properties, "required": required, "additionalProperties": False}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


ACTION_DEFINITIONS = [
    _tool("sjablonen", "Waarvan machines gemaakt kunnen worden: klaargemaakte sjablonen en besturingssystemen.", {}, []),
    _tool("stel_kopieen_voor", "Stelt voor om een klaargemaakt sjabloon te kopiëren. Maakt niets aan.",
          {"sjabloon": TEXT, **SHARED, **ADDRESS}, ["sjabloon", "aantal", "naam"]),
    _tool("stel_containers_voor", "Stelt voor om nieuwe containers te maken. Maakt niets aan.",
          {"besturingssysteem": {**TEXT, "description": "Bijvoorbeeld debian-13"}, **SHARED, **ADDRESS, "schijf_gb": NUMBER, "vlan": NUMBER,
           "script": {**TEXT, "description": "Alleen als er iets in de machine ingericht moet worden: bash-script dat na het "
                      "aanmaken als root draait. Niet interactief; op Debian eerst apt-get update."},
           "uitleg": {**TEXT, "description": "In gewone taal wat het script doet."}},
          ["besturingssysteem", "aantal", "naam"]),
    _tool("stel_vms_voor", "Stelt voor om nieuwe Linux-VM's te maken uit een beeld (vmBeelden bij sjablonen). Gebruiker "
          "en wachtwoord typt de beheerder bij het goedkeuren; vraag die niet. Maakt niets aan.",
          {"beeld": {**TEXT, "description": "Bijvoorbeeld debian-13"}, **SHARED, **ADDRESS, "schijf_gb": NUMBER, "vlan": NUMBER,
           "script": {**TEXT, "description": "Alleen als er iets geïnstalleerd moet worden: bash-script dat na de eerste "
                      "start als root draait. Niet interactief; op Debian eerst apt-get update."},
           "uitleg": {**TEXT, "description": "In gewone taal wat het script doet."}},
          ["beeld", "aantal", "naam"]),
    _tool("voorstel_status", "Of een voorstel nog wacht, goedgekeurd is en wat er gemaakt is.", {"voorstel_id": TEXT}, ["voorstel_id"]),
    _tool("beheerbare_machines", "De bestaande machines die de AI mag voorstellen te beheren.", {}, []),
    _tool("stel_aan_uit_voor", "Stelt voor om bestaande machines te starten, af te sluiten, te herstarten of hard uit te zetten. Doet niets.",
          {"machines": MACHINES,
           "actie": {**TEXT, "enum": ["starten", "afsluiten", "herstarten", "hard_uitzetten"]}}, ["machines", "actie"]),
    _tool("stel_wijziging_voor", "Stelt voor om geheugen of processors van een bestaande machine te veranderen. Verandert niets.",
          {"machine": TEXT, "geheugen_mb": NUMBER, "processors": NUMBER}, ["machine"]),
    _tool("stel_verwijderen_voor", "Stelt voor om containers te verwijderen die de monitor zelf maakte en die uit staan. Doet niets.",
          {"machines": MACHINES}, ["machines"]),
    _tool("stel_tags_voor", "Stelt voor om tags van bestaande machines toe te voegen of weg te halen. Doet niets. "
          "Tags die met ai- beginnen kunnen niet.",
          {"machines": MACHINES, "toevoegen": {"type": "array", "items": TEXT}, "weghalen": {"type": "array", "items": TEXT}},
          ["machines"]),
    _tool("stel_vlan_voor", "Stelt voor om bestaande machines in een ander VLAN te zetten. Alleen de VLAN's uit "
          "beheerbare_machines mogen. Doet niets.",
          {"machines": MACHINES, "vlan": {**NUMBER, "description": "0 = geen VLAN"},
           "netwerkkaart": {**TEXT, "description": "Alleen bij meer kaarten, bv. net1"}}, ["machines", "vlan"]),
    _tool("stel_momentopname_voor", "Stelt voor om een momentopname (snapshot) van machines te maken, bijvoorbeeld voor een "
          "wijziging. Doet niets.", {"machines": MACHINES, "naam": {**TEXT, "description": "Mag leeg blijven"}}, ["machines"]),
    _tool("stel_backup_voor", "Stelt voor om nu een back-up van machines te maken. Doet niets.", {"machines": MACHINES}, ["machines"]),
    _tool("momentopnames", "De momentopnames (snapshots) van een machine.", {"machine": TEXT}, ["machine"]),
    _tool("stel_schijf_voor", "Stelt voor om de schijf van een machine groter te maken. Doet niets.",
          {"machine": TEXT, "grootte_gb": {**NUMBER, "description": "De nieuwe totale grootte in GB"}}, ["machine", "grootte_gb"]),
    _tool("stel_terugzetten_voor", "Stelt voor om een machine terug te zetten naar een momentopname. Doet niets.",
          {"machine": TEXT, "momentopname": TEXT}, ["machine", "momentopname"]),
    _tool("stel_script_voor", "Stelt voor om een bash-script te draaien in een bestaande container met de tag ai-scripts. "
          "Niet interactief; op Debian eerst apt-get update. Doet niets.",
          {"machine": TEXT, "script": TEXT, "uitleg": {**TEXT, "description": "In gewone taal wat het doet."}},
          ["machine", "script"]),
    _tool("meldregels", "De meldregels en grenzen van de monitor.", {}, []),
    _tool("stel_meldregel_voor", "Stelt een meldregel voor; bestaat de naam al, dan wordt die regel aangepast. E-mailadressen "
          "kies je niet: die komen uit de bestaande regels. Doet niets.",
          {"naam": TEXT, "soorten": {"type": "array", "items": {**TEXT, "enum": list(get_args(Reason))}},
           "locaties": {"type": "array", "items": TEXT}, "tags": {"type": "array", "items": TEXT},
           "na_minuten": NUMBER, "ook_opgelost": SWITCH, "mail": SWITCH, "webhook": SWITCH, "aan": SWITCH},
          ["naam", "soorten"]),
    _tool("stel_grenzen_voor", "Stelt voor vanaf welk percentage geheugen of opslag als vol gemeld wordt. Doet niets.",
          {"geheugen_procent": NUMBER, "opslag_procent": NUMBER}, []),
]
