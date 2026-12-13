"""The Dutch words for every problem: the title of the line and what to do about it."""

from attention.finding import Finding
from attention.model import Reason

TEXTS: dict[Reason, tuple[str, str]] = {
    "agent_offline": ("Geen meting meer ontvangen", "Controleer of de Proxmox-server bereikbaar is, of dat de agent in dat netwerk nog draait."),
    "node_offline": ("Server {name} is niet bereikbaar", "Controleer stroom en netwerk van de server. Gasten op deze server draaien niet."),
    "always_on_stopped": ("{name} staat uit", "Dit moet altijd aan staan. Start het, of haal de tag 'always-on' in Proxmox weg als dat niet meer zo is."),
    "guest_stopped": ("{name} staat uit", "Start het als dat niet de bedoeling was."),
    "memory_high": ("{name}: geheugen {detail} vol", "Geef meer geheugen of kijk welk programma er veel gebruikt."),
    "storage_high": ("Opslag {name} {detail} vol", "Ruim bestanden of back-ups op, of voeg opslag toe voordat hij vol is."),
    "disk_failing": ("Schijf {name}: {detail}", "Zorg voor een back-up en vervang deze schijf. Kijk op het tabblad Hardware voor het serienummer."),
    "disk_watch": ("Schijf {name}: {detail}", "Houd deze schijf in de gaten en controleer de koeling."),
    "pool_degraded": ("Pool {name} is {detail}", "Een schijf van de pool doet niet mee. Kijk met zpool status op de server."),
    "pool_errors": ("Pool {name}: {detail} datafouten", "Er zijn beschadigde bestanden. Zet ze terug uit een back-up; zpool status -v toont welke."),
    "backup_job_off": ("Back-upjob naar {name} staat uit", "Zet hem in Proxmox aan onder Datacenter, Backup, als dat niet bewust is."),
    "guest_not_backed_up": ("Zonder back-up: {name}", "Voeg ze toe aan een back-upjob in Proxmox."),
    "guest_expired": ("{name} mag weg (tot {detail})", "De datum in de tag until- is voorbij. Verwijder de machine in Proxmox of geef haar een latere datum."),
    "backup_old": ("{name}: geen back-up in de laatste twee dagen", "De tag backup-daily vraagt elke dag een back-up. Kijk in Proxmox of de back-upjob loopt."),
    "certificate_expiring": ("Certificaat van {name} verloopt over {detail} dagen", "Vernieuw het certificaat van de Proxmox-server."),
}


def words_for(finding: Finding) -> tuple[str, str]:
    title, advice = TEXTS[finding.reason]
    return title.format(name=finding.subject_name, detail=finding.detail), advice
