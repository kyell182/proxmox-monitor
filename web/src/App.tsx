import { Suspense, lazy, useState } from 'react'
import { AiPanel } from './ai-panel/AiPanel'
import { collectAttention } from './attention/collectAttention'
import './attention/attention.css'
import './guests/guests.css'
import { fetchHistory, type HistoryLoader } from './history/history'
import { HistoryProvider } from './history/HistoryContext'
import { ConnectionNotice } from './shell/ConnectionNotice'
import { fetchCurrentUser, goToLogin, logOut, type CurrentUser, type UserLoader } from './shell/currentUser'
import { ThemeToggle } from './shell/ThemeToggle'
import { UserMenu } from './shell/UserMenu'
import { useCurrentUser } from './shell/useCurrentUser'
import type { Site } from './sites/site'
import { SiteDetail } from './sites/SiteDetail'
import { SiteOverview } from './sites/SiteOverview'
import { openSiteStream, type SiteStreamOpener } from './sites/siteStream'
import { useSites } from './sites/useSites'
import './sites/sites.css'

// Only administrators ever open the settings, so they are downloaded when asked for.
const SettingsPage = lazy(() => import('./settings/SettingsPage').then((module) => ({ default: module.SettingsPage })))

interface AppProps {
  loadUser?: UserLoader
  openStream?: SiteStreamOpener
  loadHistory?: HistoryLoader
  onLoginRequired?: () => void
  onLogOut?: () => void
}

/** Which location is open on the page; the assistant follows it. */
interface View {
  openSiteId: string | null
  setOpenSiteId: (id: string | null) => void
}

function Sites({ sites, openSiteId, setOpenSiteId }: { sites: Site[] } & View) {
  const attention = collectAttention(sites)
  const openSite = sites.find((site) => site.id === openSiteId)
  if (openSite) {
    return <SiteDetail site={openSite} attention={attention.filter((item) => item.siteId === openSite.id)} onBack={() => setOpenSiteId(null)} />
  }
  return <SiteOverview sites={sites} attention={attention} onOpenSite={setOpenSiteId} />
}

function Dashboard({ openStream, view }: { openStream: SiteStreamOpener; view: View }) {
  const { sites, error } = useSites(openStream)
  return (
    <>
      {error && <ConnectionNotice message={error} hasOldFigures={sites !== null} />}
      {sites ? <Sites sites={sites} {...view} /> : !error && <p className="page muted">Gegevens laden…</p>}
    </>
  )
}

interface ContentProps {
  state: ReturnType<typeof useCurrentUser>
  openStream: SiteStreamOpener
  view: View
  isInSettings: boolean
  onCloseSettings: () => void
}

function Content({ state, openStream, view, isInSettings, onCloseSettings }: ContentProps) {
  if (state.status === 'ready' && isInSettings) {
    return (
      <Suspense fallback={<p className="page muted">Laden…</p>}>
        <SettingsPage onBack={onCloseSettings} />
      </Suspense>
    )
  }
  if (state.status === 'ready') return <Dashboard openStream={openStream} view={view} />
  if (state.status === 'error') return <ConnectionNotice message={state.message} hasOldFigures={false} />
  const message = state.status === 'login-required' ? 'Doorsturen naar inloggen…' : 'Laden…'
  return <p className="page muted">{message}</p>
}

interface HeaderProps {
  user: CurrentUser | null
  viewedSiteId: string | null
  onLogOut: () => void
  onOpenSettings: () => void
}

function Header({ user, viewedSiteId, onLogOut, onOpenSettings }: HeaderProps) {
  return (
    <header className="app-header">
      <strong>Proxmox Monitor</strong>
      <span className="app-header__actions">
        {user?.role === 'admin' && <AiPanel viewedSiteId={viewedSiteId} />}
        {user?.role === 'admin' && <button className="small" onClick={onOpenSettings}>Instellingen</button>}
        {user && <UserMenu user={user} onLogOut={onLogOut} />}
        <ThemeToggle />
      </span>
    </header>
  )
}

export function App({ loadUser = fetchCurrentUser, openStream = openSiteStream, loadHistory = fetchHistory, onLoginRequired = goToLogin, onLogOut = logOut }: AppProps) {
  const state = useCurrentUser(loadUser, onLoginRequired)
  const [isInSettings, setIsInSettings] = useState(false)
  const [openSiteId, setOpenSiteId] = useState<string | null>(null)
  return (
    <HistoryProvider loader={loadHistory}>
      <Header viewedSiteId={openSiteId} user={state.status === 'ready' ? state.user : null} onLogOut={onLogOut} onOpenSettings={() => setIsInSettings(true)} />
      <Content state={state} openStream={openStream} view={{ openSiteId, setOpenSiteId }} isInSettings={isInSettings} onCloseSettings={() => setIsInSettings(false)} />
    </HistoryProvider>
  )
}
