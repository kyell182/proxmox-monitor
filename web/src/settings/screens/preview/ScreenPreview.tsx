import { useState } from 'react'
import { PREVIEW_HASH } from '../../screens/preview/messages'
import type { ScreenSettings } from '../../screens/screen'
import { usePreviewWindow } from './usePreviewWindow'
import './preview.css'

/** The screen as a tv would show it, scaled down, before anything is saved. */
export function ScreenPreview({ screen }: { screen: ScreenSettings }) {
  const [page, setPage] = useState(0)
  const { box, frame, pages, scale } = usePreviewWindow(screen, page)
  const current = pages > 0 ? page % pages : 0
  const isPaged = screen.rotateSeconds > 0 && pages > 1

  return (
    <div className="screen-preview">
      <div className="screen-preview__head">
        <strong>Voorbeeld op een tv</strong>
        {isPaged && (
          <span className="actions">
            <button type="button" className="small" onClick={() => setPage(current - 1 + pages)}>Vorige</button>
            <span className="muted">{current + 1} van {pages}</span>
            <button type="button" className="small" onClick={() => setPage(current + 1)}>Volgende</button>
          </span>
        )}
      </div>
      <div ref={box} className="screen-preview__box">
        <iframe ref={frame} title="Voorbeeld van het scherm" src={`/${PREVIEW_HASH}`} style={{ transform: `scale(${scale})` }} />
      </div>
    </div>
  )
}
