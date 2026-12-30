// The first page: totals, problems and all locations.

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
  if (sites.length === 0) {
    return (
      <div className="page">
        <h1>Overzicht</h1>
        <p>Er is nog geen locatie om te tonen. Hier komt per locatie te zien of de servers, VM's en back-ups in orde zijn.</p>
        <p className="muted">Een beheerder voegt er een toe via het tandwiel, Instellingen: Verbindingen (een Proxmox die
          de monitor zelf bereikt) of Agents (een ander netwerk).</p>
      </div>
    )
  }
  return (
    <div className="page">
      <h1>Overzicht</h1>
      <div className="tiles">
        <Tile value={`${sitesInOrder} van ${sites.length}`} label="locaties in orde" />
        <Tile value={`${running} van ${guests.length}`} label="VM's en containers aan" />
        <Tile value={String(attention.length)} label="meldingen" />
      </div>
      <AttentionList items={attention} onOpenSite={onOpenSite} shownAtFirst={5} />
      <div className="site-grid">
        {sites.map((site) => (
          <SiteCard key={site.id} site={site} attention={attention.filter((item) => item.siteId === site.id)} onOpen={() => onOpenSite(site.id)} />
        ))}
      </div>
    </div>
  )
}
