"""The kinds of problems as a person reads them on a proposal, the same words as in the settings page."""

REASON_WORDS = {
    "agent_offline": "Geen meting meer",
    "node_offline": "Server onbereikbaar",
    "always_on_stopped": "Altijd-aan-machine uit",
    "guest_stopped": "Machine gaat uit (ook zonder tag)",
    "disk_failing": "Schijf vervangen",
    "disk_watch": "Schijf in de gaten houden",
    "pool_degraded": "Pool niet in orde",
    "pool_errors": "Pool met datafouten",
    "memory_high": "Geheugen vol",
    "storage_high": "Opslag vol",
    "backup_job_off": "Back-upjob uit",
    "guest_not_backed_up": "Zonder back-up",
    "certificate_expiring": "Certificaat verloopt",
    "guest_expired": "Machine mag weg (tag until-)",
    "backup_old": "Dagelijkse back-up ontbreekt (tag backup-daily)",
}
