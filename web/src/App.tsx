import { useState } from 'react'
import { findAttention } from './attention/findAttention'
import './attention/attention.css'
import './guests/guests.css'
import { ConnectionNotice } from './shell/ConnectionNotice'
import { ThemeToggle } from './shell/ThemeToggle'
import type { Site } from './sites/site'
import { SiteDetail } from './sites/SiteDetail'
import { SiteOverview } from './sites/SiteOverview'
import { openSiteStream, type SiteStreamOpener } from './sites/siteStream'
import { useSites } from './sites/useSites'
import './sites/sites.css'

function Sites({ sites }: { sites: Site[] }) {
  const [openSiteId, setOpenSiteId] = useState<string | null>(null)
  const attention = findAttention(sites)
  const openSite = sites.find((site) => site.id === openSiteId)
  if (openSite) {
    return <SiteDetail site={openSite} attention={attention.filter((item) => item.siteId === openSite.id)} onBack={() => setOpenSiteId(null)} />
  }
  return <SiteOverview sites={sites} attention={attention} onOpenSite={setOpenSiteId} />
}

export function App({ openStream = openSiteStream }: { openStream?: SiteStreamOpener }) {
  const { sites, error } = useSites(openStream)
  return (
    <>
      <header className="app-header">
        <strong>Proxmox Monitor</strong>
        <ThemeToggle />
      </header>
      {error && <ConnectionNotice message={error} hasOldFigures={sites !== null} />}
      {sites ? <Sites sites={sites} /> : !error && <p className="page muted">Gegevens laden…</p>}
    </>
  )
}
