"""How the proposing tools are described to the model of the assistant."""

from actions import limits

TEXT, NUMBER, SWITCH = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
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
          {"besturingssysteem": {**TEXT, "description": "Bijvoorbeeld debian-13"}, **SHARED, "schijf_gb": NUMBER, "vlan": NUMBER},
          ["besturingssysteem", "aantal", "naam"]),
    _tool("voorstel_status", "Of een voorstel nog wacht, goedgekeurd is en wat er gemaakt is.", {"voorstel_id": TEXT}, ["voorstel_id"]),
]
