"""How the proposing tools are described to the model of the assistant."""

from actions import limits

TEXT, NUMBER, SWITCH = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
MACHINES = {"type": "array", "items": TEXT, "description": "Namen of nummers"}
SHARED = {
    "aantal": {**NUMBER, "description": f"1 tot {limits.MAX_MACHINES}"},
    "naam": {**TEXT, "description": "Kleine letters, cijfers en streepjes; de machines heten naam-01, naam-02, ..."},
    "geheugen_mb": NUMBER,
    "processors": NUMBER,
    "starten": SWITCH,
}


def _tool(name: str, description: str, properties: dict, required: list[str]) -> dict:
    parameters = {"type": "object", "properties": properties, "required": required, "additionalProperties": False}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


ACTION_DEFINITIONS = [
    _tool("sjablonen", "Waarvan machines gemaakt kunnen worden: klaargemaakte sjablonen en besturingssystemen.", {}, []),
    _tool("stel_kopieen_voor", "Stelt voor om een klaargemaakt sjabloon te kopiëren. Maakt niets aan.",
          {"sjabloon": TEXT, **SHARED}, ["sjabloon", "aantal", "naam"]),
    _tool("stel_containers_voor", "Stelt voor om nieuwe containers te maken. Maakt niets aan.",
          {"besturingssysteem": {**TEXT, "description": "Bijvoorbeeld debian-13"}, **SHARED, "schijf_gb": NUMBER, "vlan": NUMBER,
           "script": {**TEXT, "description": "Alleen als er iets in de machine ingericht moet worden: bash-script dat na het "
                      "aanmaken als root draait. Niet interactief; op Debian eerst apt-get update."},
           "uitleg": {**TEXT, "description": "In gewone taal wat het script doet."}},
          ["besturingssysteem", "aantal", "naam"]),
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
    _tool("stel_momentopname_voor", "Stelt voor om een momentopname (snapshot) van machines te maken, bijvoorbeeld voor een "
          "wijziging. Doet niets.", {"machines": MACHINES, "naam": {**TEXT, "description": "Mag leeg blijven"}}, ["machines"]),
    _tool("stel_backup_voor", "Stelt voor om nu een back-up van machines te maken. Doet niets.", {"machines": MACHINES}, ["machines"]),
]
