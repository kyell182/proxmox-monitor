import { useState } from 'react'
import { findAttention } from './attention/findAttention'
import './attention/attention.css'
import './guests/guests.css'
import { ConnectionNotice } from './shell/ConnectionNotice'
import { ThemeToggle } from './shell/ThemeToggle'
import { fetchSites } from './sites/fetchSites'
import type { Site } from './sites/site'
import { SiteDetail } from './sites/SiteDetail'
import { SiteOverview } from './sites/SiteOverview'
import { useSites, type SitesLoader } from './sites/useSites'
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

export function App({ loadSites = fetchSites }: { loadSites?: SitesLoader }) {
  const { sites, error } = useSites(loadSites)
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
