/** Tags that belong together share a colour. */
export type TagGroup = 'alerts' | 'backup' | 'upkeep' | 'ai'

export const TAG_GROUPS: { key: TagGroup; title: string }[] = [
  { key: 'alerts', title: 'Bewaking en meldingen' },
  { key: 'backup', title: 'Back-up' },
  { key: 'upkeep', title: 'Beheer' },
  { key: 'ai', title: 'AI' },
]

/** Every tag the monitor acts on. `server/attention/tags.py` is what really happens. */
export interface KnownTag {
  /** As typed in Proxmox. */
  tag: string
  group: TagGroup
  /** Of its badge, so that tags are told apart at a glance. */
  color: string
  /** Set when something follows the tag, such as a date or a name. */
  prefix?: string
  /** The short word next to a machine. */
  label: string
  does: string
}

export const KNOWN_TAGS: KnownTag[] = [
  { tag: 'always-on', group: 'alerts', color: '#14b8a6', label: 'altijd aan', does: 'Hoort altijd aan te staan. Staat ze uit, dan is dat een probleem.' },
  { tag: 'important', group: 'alerts', color: '#e11d48', label: 'belangrijk', does: 'Elk probleem met deze machine is meteen rood en wordt zonder wachttijd gemaild.' },
  { tag: 'maintenance', group: 'alerts', color: '#f59e0b', label: 'onderhoud', does: 'Tijdelijk geen meldingen. Het label blijft zichtbaar, zodat de tag niet vergeten wordt.' },
  { tag: 'no-alerts', group: 'alerts', color: '#94a3b8', label: 'geen meldingen', does: 'Nooit een melding over deze machine.' },
  { tag: 'no-monitor', group: 'alerts', color: '#64748b', label: 'niet volgen', does: 'De monitor en de AI slaan de machine helemaal over. Ze staat daarom ook niet in deze lijst.' },
  { tag: 'no-backup', group: 'backup', color: '#a16207', label: 'geen back-up', does: 'Hoeft niet in een back-upjob te zitten.' },
  { tag: 'backup-daily', group: 'backup', color: '#84cc16', label: 'dagelijkse back-up', does: 'Waarschuwt als er in de laatste twee dagen geen gelukte back-up was.' },
  { tag: 'internet', group: 'upkeep', color: '#f97316', label: 'internet', does: 'Van buitenaf bereikbaar. Een ontbrekende back-up is dan rood in plaats van oranje.' },
  { tag: 'no-optimize', group: 'ai', color: '#0ea5e9', label: 'vaste grootte', does: 'De AI stelt geen ander geheugen of andere processorkernen voor.' },
  { tag: 'until-JJJJ-MM-DD', group: 'upkeep', color: '#d946ef', prefix: 'until-', label: 'tot', does: 'Na die dag meldt de monitor dat de machine weg mag. Hij verwijdert zelf niets.' },
  { tag: 'owner-naam', group: 'upkeep', color: '#6366f1', prefix: 'owner-', label: 'van', does: 'Van wie de machine is. Te gebruiken als filter in de meldregels en bij het zoeken op de kaart.' },
  { tag: 'ai-template', group: 'ai', color: '#8b5cf6', label: 'sjabloon', does: 'De AI mag voorstellen om er kopieën van te maken.' },
  { tag: 'ai-protected', group: 'ai', color: '#ec4899', label: 'AI blijft eraf', does: 'De AI kan niets voorstellen voor deze machine.' },
  { tag: 'ai-no-delete', group: 'ai', color: '#fb7185', label: 'niet verwijderen', does: 'De monitor en de AI kunnen de machine niet verwijderen. De rest blijft werken.' },
  { tag: 'ai-no-vlan', group: 'ai', color: '#f43f5e', label: 'vast netwerk', does: 'De AI kan het VLAN van deze machine niet wijzigen.' },
  { tag: 'ai-scripts', group: 'ai', color: '#22c55e', label: 'scripts mogen', does: 'De AI mag een script voorstellen voor deze container. Een beheerder keurt elk script goed.' },
]
