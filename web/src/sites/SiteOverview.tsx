import type { AttentionItem } from '../attention/attention'
import { AttentionList } from '../attention/AttentionList'
import { SiteCard } from './SiteCard'
import type { Site } from './site'

interface SiteOverviewProps {
  sites: Site[]
  attention: AttentionItem[]
  onOpenSite: (siteId: string) => void
}

function Tile({ value, label }: { value: string; label: string }) {
  return (
    <div className="tile">
      <strong>{value}</strong>
      <span className="muted">{label}</span>
    </div>
  )
}

export function SiteOverview({ sites, attention, onOpenSite }: SiteOverviewProps) {
  const guests = sites.flatMap((site) => site.guests)
  const running = guests.filter((guest) => guest.status === 'running').length
  const sitesInOrder = sites.filter((site) => !attention.some((item) => item.siteId === site.id)).length
  return (
    <div className="page">
      <h1>Overzicht</h1>
      <div className="tiles">
        <Tile value={`${sitesInOrder} van ${sites.length}`} label="locaties in orde" />
        <Tile value={`${running} van ${guests.length}`} label="VM's en containers aan" />
        <Tile value={String(attention.length)} label="meldingen" />
      </div>
      <AttentionList items={attention} onOpenSite={onOpenSite} />
      <div className="site-grid">
        {sites.map((site) => (
          <SiteCard key={site.id} site={site} attention={attention.filter((item) => item.siteId === site.id)} onOpen={() => onOpenSite(site.id)} />
        ))}
      </div>
    </div>
  )
}
