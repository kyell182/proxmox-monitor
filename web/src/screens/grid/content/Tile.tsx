import type { Site } from '../../../sites/site'
import type { Block, BlockKind } from '../../screen'
import { BlockContent } from './BlockContent'
import { GRID, needsSite } from '../blocks'
import { Fit, type FitRule } from '../scale/Fit'
import { TrueSize } from '../scale/TrueSize'

/** The blocks that stretch to any room, with the size at which they look right; the others are measured. */
const RULES: Partial<Record<BlockKind, FitRule>> = {
  history: { design: { width: 620, height: 340 } },
  guests: { design: { width: 700, height: 300 }, isPaged: true },
  clock: { design: { width: 300, height: 170 } },
}
const MEASURED: FitRule = {}

const percent = (cells: number, of: number) => `${(cells / of) * 100}%`

interface TileProps {
  block: Block
  sites: Site[]
  round: number
  /** Lies over another block, so it may not be seen through. */
  isOnTop: boolean
}

export function Tile({ block, sites, round, isOnTop }: TileProps) {
  const own = block.siteId ? sites.filter((site) => site.id === block.siteId) : needsSite(block.kind) ? sites.slice(0, 1) : sites
  const place = { left: percent(block.x, GRID.columns), top: percent(block.y, GRID.rows), width: percent(block.w, GRID.columns), height: percent(block.h, GRID.rows) }
  const isNamed = needsSite(block.kind) && own.length > 0 && sites.length > 1
  const name = isNamed && <h3 className="screen-tile__site">{own[0].name}</h3>
  const content = (
    <div className="screen-tile__content">
      <BlockContent block={block} sites={own} round={round} />
    </div>
  )
  return (
    <section className={`screen-tile screen-tile--${block.kind} ${isOnTop ? 'screen-tile--over' : ''}`} style={place}>
      {/* The map zooms itself to its block, and draws its lines wrongly inside anything that is scaled. */}
      {block.kind === 'map' ? (
        <div className="screen-fit screen-fit--plain">{name}<TrueSize>{content}</TrueSize></div>
      ) : (
        <Fit rule={RULES[block.kind] ?? MEASURED} chosen={block.scale / 100}>{name}{content}</Fit>
      )}
    </section>
  )
}
