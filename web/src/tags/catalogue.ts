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
  /** Set when something follows the tag, such as a date or a name. */
  prefix?: string
  /** The short word next to a machine. */
  label: string
  does: string
}

export const KNOWN_TAGS: KnownTag[] = [
  { tag: 'always-on', group: 'alerts', label: 'altijd aan', does: 'Hoort altijd aan te staan. Staat ze uit, dan is dat een probleem.' },
  { tag: 'important', group: 'alerts', label: 'belangrijk', does: 'Elk probleem met deze machine is meteen rood en wordt zonder wachttijd gemaild.' },
  { tag: 'maintenance', group: 'alerts', label: 'onderhoud', does: 'Tijdelijk geen meldingen. Het label blijft zichtbaar, zodat de tag niet vergeten wordt.' },
  { tag: 'no-alerts', group: 'alerts', label: 'geen meldingen', does: 'Nooit een melding over deze machine.' },
  { tag: 'no-monitor', group: 'alerts', label: 'niet volgen', does: 'De monitor en de AI slaan de machine helemaal over. Ze staat daarom ook niet in deze lijst.' },
  { tag: 'no-backup', group: 'backup', label: 'geen back-up', does: 'Hoeft niet in een back-upjob te zitten.' },
  { tag: 'backup-daily', group: 'backup', label: 'dagelijkse back-up', does: 'Waarschuwt als er in de laatste twee dagen geen gelukte back-up was.' },
  { tag: 'internet', group: 'upkeep', label: 'internet', does: 'Van buitenaf bereikbaar. Een ontbrekende back-up is dan rood in plaats van oranje.' },
  { tag: 'no-optimize', group: 'ai', label: 'vaste grootte', does: 'De AI stelt geen ander geheugen of andere processorkernen voor.' },
  { tag: 'until-JJJJ-MM-DD', group: 'upkeep', prefix: 'until-', label: 'tot', does: 'Na die dag meldt de monitor dat de machine weg mag. Hij verwijdert zelf niets.' },
  { tag: 'owner-naam', group: 'upkeep', prefix: 'owner-', label: 'van', does: 'Van wie de machine is. Te gebruiken als filter in de meldregels en bij het zoeken op de kaart.' },
  { tag: 'ai-template', group: 'ai', label: 'sjabloon', does: 'De AI mag voorstellen om er kopieën van te maken.' },
  { tag: 'ai-protected', group: 'ai', label: 'AI blijft eraf', does: 'De AI kan niets voorstellen voor deze machine.' },
  { tag: 'ai-scripts', group: 'ai', label: 'scripts mogen', does: 'De AI mag een script voorstellen voor deze container. Een beheerder keurt elk script goed.' },
]
