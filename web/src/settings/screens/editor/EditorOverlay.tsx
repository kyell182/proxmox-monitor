import ReactGridLayout, { noCompactor, type Layout } from 'react-grid-layout'
import 'react-grid-layout/css/styles.css'
import { GRID, labelOf } from '../../../screens/grid/blocks'
import type { Block } from '../../../screens/screen'
import { TV_WIDTH } from '../preview/usePreviewWindow'

/** Blocks neither move each other away nor lie on top of each other. */
const STAY_PUT = { ...noCompactor, preventCollision: true }

interface EditorOverlayProps {
  width: number
  blocks: Block[]
  selected: string | null
  onSelect: (id: string) => void
  onRemove: (id: string) => void
  onBlocks: (blocks: Block[]) => void
}

/** The same grid as the screen has, scaled like the preview underneath. */
function gridOf(width: number) {
  const scale = width / TV_WIDTH
  const height = (width * 9) / 16
  const gap = GRID.gap * scale
  const padding = GRID.padding * scale
  const rowHeight = (height - 2 * padding - (GRID.rows - 1) * gap) / GRID.rows
  return { height, config: { cols: GRID.columns, maxRows: GRID.rows, rowHeight, margin: [gap, gap] as const, containerPadding: [padding, padding] as const } }
}

export function EditorOverlay({ width, blocks, selected, onSelect, onRemove, onBlocks }: EditorOverlayProps) {
  const { height, config } = gridOf(width)
  const place = (layout: Layout) =>
    onBlocks(blocks.map((block) => {
      const item = layout.find((entry) => entry.i === block.id)
      return item ? { ...block, x: item.x, y: item.y, w: item.w, h: item.h } : block
    }))

  return (
    <ReactGridLayout
      className="editor-grid"
      style={{ height }}
      autoSize={false}
      width={width}
      layout={blocks.map(({ id, x, y, w, h }) => ({ i: id, x, y, w, h, minW: 2, minH: 1 }))}
      gridConfig={config}
      compactor={STAY_PUT}
      dragConfig={{ cancel: '.editor-block__remove' }}
      onDragStop={(layout, _before, item) => {
        place(layout)
        if (item) onSelect(item.i)
      }}
      onResizeStop={place}
    >
      {blocks.map((block) => (
        <div key={block.id} className={`editor-block ${block.id === selected ? 'editor-block--selected' : ''}`} onClick={() => onSelect(block.id)}>
          <span className="editor-block__name">{labelOf(block.kind)}</span>
          <button type="button" className="editor-block__remove" aria-label={`${labelOf(block.kind)} weghalen`} onClick={() => onRemove(block.id)}>✕</button>
        </div>
      ))}
    </ReactGridLayout>
  )
}
