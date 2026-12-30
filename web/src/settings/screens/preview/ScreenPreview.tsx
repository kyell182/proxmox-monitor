// The preview: the real screen in a small window.

import { useState, type ReactNode } from 'react'
import { PREVIEW_HASH } from '../../../screens/preview/messages'
import type { ScreenSettings } from '../../../screens/screen'
import { usePreviewWindow } from './usePreviewWindow'
import './preview.css'

interface ScreenPreviewProps {
  screen: ScreenSettings
  /** Set by the editor, which chooses the page itself. */
  page?: number
  /** Drawn on top of the preview, told how wide it is. */
  overlay?: (width: number) => ReactNode
}

function Turner({ current, pages, onPage }: { current: number; pages: number; onPage: (page: number) => void }) {
  return (
    <span className="actions">
      <button type="button" className="small" onClick={() => onPage(current - 1 + pages)}>Vorige</button>
      <span className="muted">{current + 1} van {pages}</span>
      <button type="button" className="small" onClick={() => onPage(current + 1)}>Volgende</button>
    </span>
  )
}

/** The screen as a tv would show it, scaled down, before anything is saved. */
export function ScreenPreview({ screen, page, overlay }: ScreenPreviewProps) {
  const [turned, setTurned] = useState(0)
  const { box, frame, pages, scale, size } = usePreviewWindow(screen, page ?? turned)
  const shape = size.width / size.height
  const current = pages > 0 ? turned % pages : 0
  const isTurnable = page === undefined && screen.rotateSeconds > 0 && pages > 1

  return (
    <div className="screen-preview">
      <div className="screen-preview__head">
        <strong>Voorbeeld op een tv</strong>
        {isTurnable && <Turner current={current} pages={pages} onPage={setTurned} />}
      </div>
      <div ref={box} className="screen-preview__box" style={{ aspectRatio: shape, maxWidth: `calc(62vh * ${shape})` }}>
        <iframe ref={frame} title="Voorbeeld van het scherm" src={`/${PREVIEW_HASH}`} style={{ width: size.width, height: size.height, transform: `scale(${scale})` }} />
        {overlay?.(scale * size.width)}
      </div>
    </div>
  )
}
