import { useState } from 'react'
import { BLOCK_KINDS } from '../../../screens/grid/blocks'
import { canvasSize } from '../../../screens/grid/canvas'
import { usePreviewSites } from '../../../screens/preview/usePreviewSites'
import type { BlockKind, ScreenPage, ScreenSettings } from '../../../screens/screen'
import { ScreenPreview } from '../preview/ScreenPreview'
import { BlockPanel } from './BlockPanel'
import { EditorOverlay } from './EditorOverlay'
import { PageTabs } from './PageTabs'
import { useEditedPages } from './useEditedPages'
import './editor.css'

/** Arranging a screen by hand: drag and size the blocks on top of what the tv will show. */
export function ScreenEditor({ screen, onPages }: { screen: ScreenSettings; onPages: (pages: ScreenPage[]) => void }) {
  const sites = usePreviewSites().sites ?? []
  const pages = screen.pages ?? []
  const canvas = canvasSize(screen.canvas)
  const edited = useEditedPages(pages, onPages, sites[0]?.id ?? '')
  const [isFull, setIsFull] = useState(false)
  const add = (kind: BlockKind) => setIsFull(!edited.add(kind))

  return (
    <div className="screen-editor">
      <PageTabs count={pages.length} current={edited.page} onChoose={edited.setPage} onAdd={edited.addPage} onRemove={edited.removePage} />
      <label>
        Blok toevoegen
        <select value="" onChange={(event) => add(event.target.value as BlockKind)}>
          <option value="" disabled>Kies wat erbij moet…</option>
          {BLOCK_KINDS.map(({ key, label }) => <option key={key} value={key}>{label}</option>)}
        </select>
      </label>
      {isFull && <p className="alert">Deze pagina is vol: maak een blok kleiner, haal er een weg of voeg een pagina toe.</p>}
      <p className="muted">Sleep een blok waar je wilt en trek aan een rand of hoek om het groter of kleiner te maken, zoals een venster. Klik erop om in te stellen wat erin staat; het blok waar je op klikt komt bovenop.</p>
      {edited.block && <BlockPanel key={edited.block.id} block={edited.block} sites={sites} canvas={canvas} onChange={edited.change} />}
      <ScreenPreview
        screen={screen}
        page={edited.page}
        overlay={(width) => <EditorOverlay width={width} canvas={canvas} blocks={edited.blocks} selected={edited.selected} onSelect={edited.select} onRemove={edited.remove} onBlocks={edited.setBlocks} />}
      />
    </div>
  )
}
