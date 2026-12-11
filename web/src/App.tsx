import { useState } from 'react'
import { findAttention } from './attention/findAttention'
import './attention/attention.css'
import './guests/guests.css'
import { ThemeToggle } from './shell/ThemeToggle'
import { SAMPLE_SITES } from './sites/sampleSites'
import { SiteDetail } from './sites/SiteDetail'
import { SiteOverview } from './sites/SiteOverview'
import './sites/sites.css'

export function App() {
  const [openSiteId, setOpenSiteId] = useState<string | null>(null)
  const attention = findAttention(SAMPLE_SITES)
  const openSite = SAMPLE_SITES.find((site) => site.id === openSiteId)

  return (
    <>
      <header className="app-header">
        <strong>Proxmox Monitor</strong>
        <ThemeToggle />
      </header>
      {openSite ? (
        <SiteDetail site={openSite} attention={attention.filter((item) => item.siteId === openSite.id)} onBack={() => setOpenSiteId(null)} />
      ) : (
        <SiteOverview sites={SAMPLE_SITES} attention={attention} onOpenSite={setOpenSiteId} />
      )}
    </>
  )
}
