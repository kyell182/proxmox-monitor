import { buildPages, type ScreenPage } from './buildPages'
import type { ScreenData } from './screen'
import { useRotation } from './useRotation'

function Page({ page, zoom }: { page: ScreenPage; zoom: number }) {
  return (
    <section className="screen__page">
      <h2 className="screen__title">{page.title}</h2>
      {page.keepsOwnSize ? <div className="screen__unzoomed" style={{ zoom: 1 / zoom }}>{page.content}</div> : page.content}
    </section>
  )
}

export function ScreenPages({ data }: { data: ScreenData }) {
  const pages = buildPages(data)
  const current = useRotation(pages.length, data.screen.rotateSeconds)
  const zoom = data.screen.zoomPercent / 100
  if (data.screen.rotateSeconds === 0) return <>{pages.map((page) => <Page key={page.key} page={page} zoom={zoom} />)}</>
  if (pages.length === 0) return <p className="muted">Niets om te tonen.</p>
  return (
    <>
      <span className="screen__turn muted">{current + 1} van {pages.length}</span>
      <Page key={pages[current].key} page={pages[current]} zoom={zoom} />
    </>
  )
}
