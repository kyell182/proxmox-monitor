import ReactGridLayout, { noCompactor, type Layout } from 'react-grid-layout'
import 'react-grid-layout/css/styles.css'
import { GRID, SMALLEST_BLOCK, labelOf } from '../../../screens/grid/blocks'
import type { Size } from '../../../screens/grid/canvas'
import type { Block } from '../../../screens/screen'

/** Frames go where they are put, also over each other, like windows. */
const FREE = { ...noCompactor, allowOverlap: true }
const EVERY_EDGE = { handles: ['n', 'e', 's', 'w', 'ne', 'nw', 'se', 'sw'] as const }

interface EditorOverlayProps {
  width: number
  canvas: Size
  blocks: Block[]
  selected: string | null
  onSelect: (id: string) => void
  onRemove: (id: string) => void
  onBlocks: (blocks: Block[]) => void
}

/** The cells of the canvas, scaled like the preview underneath. */
function gridOf(width: number, canvas: Size) {
  const height = (width * canvas.height) / canvas.width
  const config = { cols: GRID.columns, maxRows: GRID.rows, rowHeight: height / GRID.rows, margin: [0, 0] as const, containerPadding: [0, 0] as const }
  return { height, config }
}

/** The block that was touched last lies on top, here and on the screen. */
function onTop(blocks: Block[], id: string): Block[] {
  return [...blocks.filter((block) => block.id !== id), ...blocks.filter((block) => block.id === id)]
}

export function EditorOverlay({ width, canvas, blocks, selected, onSelect, onRemove, onBlocks }: EditorOverlayProps) {
  const { height, config } = gridOf(width, canvas)
  const choose = (id: string, next = blocks) => {
    onBlocks(onTop(next, id))
    onSelect(id)
  }
  const place = (layout: Layout, id: string) =>
    choose(id, blocks.map((block) => {
      const item = layout.find((entry) => entry.i === block.id)
      return item ? { ...block, x: item.x, y: item.y, w: item.w, h: item.h } : block
    }))

  return (
    <ReactGridLayout
      className="editor-grid"
      style={{ height }}
      autoSize={false}
      width={width}
      layout={blocks.map(({ id, x, y, w, h }) => ({ i: id, x, y, w, h, minW: SMALLEST_BLOCK.w, minH: SMALLEST_BLOCK.h }))}
      gridConfig={config}
      compactor={FREE}
      resizeConfig={EVERY_EDGE}
      dragConfig={{ cancel: '.editor-block__remove' }}
      onDragStop={(layout, _before, item) => item && place(layout, item.i)}
      onResizeStop={(layout, _before, item) => item && place(layout, item.i)}
    >
      {blocks.map((block) => (
        <div key={block.id} className={`editor-block ${block.id === selected ? 'editor-block--selected' : ''}`} onClick={() => choose(block.id)}>
          <span className="editor-block__name">{labelOf(block.kind)}</span>
          <button type="button" className="editor-block__remove" aria-label={`${labelOf(block.kind)} weghalen`} onClick={(event) => { event.stopPropagation(); onRemove(block.id) }}>✕</button>
        </div>
      ))}
    </ReactGridLayout>
  )
}
