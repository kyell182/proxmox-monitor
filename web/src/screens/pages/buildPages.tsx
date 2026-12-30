// Divides the chosen parts over pages.

import type { ReactNode } from 'react'
import { AttentionList } from '../../attention/AttentionList'
import { collectAttention } from '../../attention/collectAttention'
import { SiteCard } from '../../sites/SiteCard'
import type { Site } from '../../sites/site'
import { PANELS, type PanelKey, type ScreenData } from '../screen'
import { rowsPerScreen } from './guestParts'
import { sitePages, type Part, type SitePanel } from './sitePages'

type OverviewPanel = Exclude<PanelKey, SitePanel>

const OVERVIEW: Record<OverviewPanel, (sites: Site[]) => ReactNode> = {
  attention: (sites) => {
    const items = collectAttention(sites)
    return items.length > 0 ? <AttentionList items={items} /> : <p className="card">Alles is in orde.</p>
  },
  locations: (sites) => (
    <div className="site-grid">
      {sites.map((site) => <SiteCard key={site.id} site={site} attention={site.attention} onOpen={() => undefined} />)}
    </div>
  ),
}

function isOverview(panel: PanelKey): panel is OverviewPanel {
  return panel === 'attention' || panel === 'locations'
}

/** The chosen panels in order: those over all locations once, the others once per location. */
export function buildPages({ screen, sites }: ScreenData, height = window.innerHeight): Part[] {
  const rows = screen.rotateSeconds > 0 ? rowsPerScreen(height, screen.zoomPercent) : null
  const layout = { rows, period: screen.historyPeriod }
  return PANELS.filter(({ key }) => screen.panels.includes(key)).flatMap<Part>(({ key, label }) => {
    if (isOverview(key)) return [{ key, title: label, content: OVERVIEW[key](sites) }]
    return sites.flatMap((site) => sitePages(key, label, site, layout))
  })
}
