import type { Site } from '../../sites/site'
import type { Block, BlockKind } from '../screen'
import { BlockContent } from './BlockContent'
import { GRID, needsSite } from './blocks'
import type { Size } from './canvas'
import { Fit } from './Fit'

/** The sizes at which the blocks that stretch to any room look right; the others are measured. */
const DESIGNS: Partial<Record<BlockKind, Size>> = {
  history: { width: 620, height: 340 },
  guests: { width: 700, height: 300 },
  clock: { width: 300, height: 170 },
}

const percent = (cells: number, of: number) => `${(cells / of) * 100}%`

export function Tile({ block, sites, round }: { block: Block; sites: Site[]; round: number }) {
  const own = block.siteId ? sites.filter((site) => site.id === block.siteId) : needsSite(block.kind) ? sites.slice(0, 1) : sites
  const place = { left: percent(block.x, GRID.columns), top: percent(block.y, GRID.rows), width: percent(block.w, GRID.columns), height: percent(block.h, GRID.rows) }
  const isNamed = needsSite(block.kind) && own.length > 0 && sites.length > 1
  const content = (
    <>
      {isNamed && <h3 className="screen-tile__site">{own[0].name}</h3>}
      <div className="screen-tile__content">
        <BlockContent block={block} sites={own} round={round} />
      </div>
    </>
  )
  return (
    <section className={`screen-tile screen-tile--${block.kind}`} style={place}>
      {/* The map zooms itself to its block, and draws its lines wrongly inside a scaled box of its own. */}
      {block.kind === 'map' ? <div className="screen-fit screen-fit--plain">{content}</div> : <Fit design={DESIGNS[block.kind]} chosen={block.scale / 100}>{content}</Fit>}
    </section>
  )
}
