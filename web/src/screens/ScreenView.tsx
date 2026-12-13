import { useEffect, useMemo } from 'react'
import '../attention/attention.css'
import '../guests/guests.css'
import { HistoryProvider } from '../history/HistoryContext'
import '../sites/sites.css'
import { ScreenPages } from './ScreenPages'
import { screenHistory } from './screenApi'
import { useScreenData } from './useScreenData'
import './screen.css'

/** A monitor or tv: only looking, no buttons, and no login but the key in its link. */
export function ScreenView({ token }: { token: string }) {
  const { data, error } = useScreenData(token)
  const loadHistory = useMemo(() => screenHistory(token), [token])
  const theme = data?.screen.theme ?? 'dark'
  const palette = data?.screen.palette ?? 'default'
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    document.documentElement.dataset.palette = palette
    document.title = data ? `${data.screen.name} · Proxmox Monitor` : 'Proxmox Monitor'
  }, [theme, palette, data])

  return (
    <HistoryProvider loader={loadHistory}>
      <main className="screen" style={{ zoom: (data?.screen.zoomPercent ?? 100) / 100 }}>
        {error && <p className="alert">{error}</p>}
        {data ? <ScreenPages data={data} /> : !error && <p className="muted">Gegevens laden…</p>}
      </main>
    </HistoryProvider>
  )
}
