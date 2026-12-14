import { useEffect } from 'react'
import '../attention/attention.css'
import '../guests/guests.css'
import '../sites/sites.css'
import { GridPages } from './grid/GridPages'
import { ScreenPages, type Turning } from './pages/ScreenPages'
import type { ScreenData } from './screen'
import './screen.css'

/** What a screen shows, in its own colours and size. */
export function ScreenStage({ data, error, turning }: { data: ScreenData | null; error: string | null; turning?: Turning }) {
  const theme = data?.screen.theme ?? 'dark'
  const palette = data?.screen.palette ?? 'default'
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    document.documentElement.dataset.palette = palette
  }, [theme, palette])

  // A layout arranged by hand fills the screen exactly and sizes each block itself.
  if (data?.screen.pages?.length) {
    return (
      <main className="screen screen--grid">
        {error && <p className="alert screen__error">{error}</p>}
        <GridPages data={data} turning={turning} />
      </main>
    )
  }
  return (
    <main className="screen" style={{ zoom: (data?.screen.zoomPercent ?? 100) / 100 }}>
      {error && <p className="alert">{error}</p>}
      {data ? <ScreenPages data={data} turning={turning} /> : !error && <p className="muted">Gegevens laden…</p>}
    </main>
  )
}
