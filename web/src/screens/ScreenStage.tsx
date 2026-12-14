import { useEffect } from 'react'
import '../attention/attention.css'
import '../guests/guests.css'
import { ScreenLineStyle } from '../map/lines/style/LineStyleContext'
import { DEFAULT_LINE_STYLE } from '../map/lines/style/lineStyle'
import '../sites/sites.css'
import { canvasSize } from './grid/canvas'
import { GridPages } from './grid/GridPages'
import { ScaledCanvas } from './grid/scale/ScaledCanvas'
import { ScreenPages, type Turning } from './pages/ScreenPages'
import type { ScreenData } from './screen'
import './screen.css'
import { applyTransparent } from './transparent'

/** What a screen shows, in its own colours and size. */
export function ScreenStage({ data, error, turning }: { data: ScreenData | null; error: string | null; turning?: Turning }) {
  const theme = data?.screen.theme ?? 'dark'
  const palette = data?.screen.palette ?? 'default'
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    document.documentElement.dataset.palette = palette
    applyTransparent()
  }, [theme, palette])

  const numbering = data?.screen.showPageNumber === false ? 'screen--unnumbered' : ''
  const lines = data?.screen.lineStyle ?? DEFAULT_LINE_STYLE

  // A layout arranged by hand is drawn on its own canvas and sizes each block itself.
  if (data?.screen.pages?.length) {
    return (
      <main className={`screen screen--grid ${numbering}`}>
        {error && <p className="alert screen__error">{error}</p>}
        <ScreenLineStyle.Provider value={lines}>
          <ScaledCanvas size={canvasSize(data.screen.canvas)} margin={data.screen.marginPercent}>
            <GridPages data={data} turning={turning} />
          </ScaledCanvas>
        </ScreenLineStyle.Provider>
      </main>
    )
  }
  return (
    <main className={`screen ${numbering}`} style={{ zoom: (data?.screen.zoomPercent ?? 100) / 100, padding: data?.screen.marginPercent ? `${data.screen.marginPercent}vmin` : undefined }}>
      {error && <p className="alert">{error}</p>}
      <ScreenLineStyle.Provider value={lines}>
        {data ? <ScreenPages data={data} turning={turning} /> : !error && <p className="muted">Gegevens laden…</p>}
      </ScreenLineStyle.Provider>
    </main>
  )
}
