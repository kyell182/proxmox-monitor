// Shows the pages of a screen in turn.

import { useEffect } from 'react'
import type { ScreenData } from '../screen'
import { buildPages } from './buildPages'
import type { Part } from './sitePages'
import { useRotation } from './useRotation'

function Page({ page, zoom }: { page: Part; zoom: number }) {
  return (
    <section className="screen__page">
      <h2 className="screen__title">{page.title}</h2>
      {page.keepsOwnSize ? <div className="screen__unzoomed" style={{ zoom: 1 / zoom }}>{page.content}</div> : page.content}
    </section>
  )
}

/** For the preview, which turns the pages by hand instead of by the clock. */
export interface Turning {
  page: number
  onPages: (count: number) => void
}

export function ScreenPages({ data, turning }: { data: ScreenData; turning?: Turning }) {
  const pages = buildPages(data)
  const rotated = useRotation(pages.length, turning ? 0 : data.screen.rotateSeconds)
  const current = turning && pages.length > 0 ? turning.page % pages.length : rotated
  const zoom = data.screen.zoomPercent / 100
  const onPages = turning?.onPages
  useEffect(() => onPages?.(pages.length), [onPages, pages.length])

  if (data.screen.rotateSeconds === 0) return <>{pages.map((page) => <Page key={page.key} page={page} zoom={zoom} />)}</>
  if (pages.length === 0) return <p className="muted">Niets om te tonen.</p>
  return (
    <>
      <span className="screen__turn muted">{current + 1} van {pages.length}</span>
      <Page key={pages[current].key} page={pages[current]} zoom={zoom} />
    </>
  )
}
