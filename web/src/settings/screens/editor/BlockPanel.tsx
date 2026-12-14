import { TIMEFRAMES, type Timeframe } from '../../../history/history'
import { METRICS, type MetricKey } from '../../../history/metrics'
import { BLOCK_KINDS, choosesGuests, needsSite } from '../../../screens/grid/blocks'
import { MOST_MACHINE_LINES } from '../../../screens/grid/content/MachineChart'
import type { Size } from '../../../screens/grid/canvas'
import type { Block, BlockKind } from '../../../screens/screen'
import type { Site } from '../../../sites/site'
import { GuestChooser } from './GuestChooser'
import { MapFraming } from './MapFraming'

/** 0 follows the size of the block; a percentage is the largest it may be. */
const SCALES = [0, 60, 80, 100, 125, 150, 200]
const CHART_OF_ALL = `Het totaal van de locatie. Vink machines aan voor een lijn per machine (hooguit ${MOST_MACHINE_LINES}).`

interface BlockPanelProps {
  block: Block
  sites: Site[]
  canvas: Size
  onChange: (changes: Partial<Block>) => void
}

function Choice<Value extends string>({ label, value, options, onChange }: { label: string; value: Value; options: { key: Value; label: string }[]; onChange: (value: Value) => void }) {
  return (
    <label>
      {label}
      <select value={value} onChange={(event) => onChange(event.target.value as Value)}>
        {options.map((option) => <option key={option.key} value={option.key}>{option.label}</option>)}
      </select>
    </label>
  )
}

function Basics({ block, sites, onChange }: Omit<BlockPanelProps, 'canvas'>) {
  const locations = sites.map((site) => ({ key: site.id, label: site.name }))
  const choose = (kind: BlockKind) => onChange({ kind, siteId: needsSite(kind) ? block.siteId || (sites[0]?.id ?? '') : block.siteId })
  return (
    <div className="form-grid">
      <Choice label="Wat" value={block.kind} options={BLOCK_KINDS} onChange={choose} />
      {block.kind !== 'text' && block.kind !== 'clock' && (
        <Choice label="Locatie" value={block.siteId} options={needsSite(block.kind) ? locations : [{ key: '', label: 'Alle locaties' }, ...locations]} onChange={(siteId) => onChange({ siteId })} />
      )}
      {block.kind === 'history' && (
        <>
          <Choice<MetricKey> label="Grafiek" value={block.metric} options={METRICS} onChange={(metric) => onChange({ metric })} />
          <Choice<Timeframe> label="Over" value={block.period} options={TIMEFRAMES.map(({ value, label }) => ({ key: value, label: `Laatste ${label.toLowerCase()}` }))} onChange={(period) => onChange({ period })} />
        </>
      )}
      {block.kind !== 'map' && (
        <Choice label="Tekstgrootte" value={String(block.scale)} options={SCALES.map((scale) => ({ key: String(scale), label: scale ? `${scale}%` : 'Past in het kader' }))} onChange={(scale) => onChange({ scale: Number(scale) })} />
      )}
      {block.kind === 'text' && <label>Tekst<input maxLength={200} value={block.text} onChange={(event) => onChange({ text: event.target.value })} /></label>}
    </div>
  )
}

/** Everything about the chosen block. */
export function BlockPanel({ block, sites, canvas, onChange }: BlockPanelProps) {
  const site = sites.find((entry) => entry.id === block.siteId) ?? sites[0]
  return (
    <fieldset className="block-panel">
      <legend>Gekozen blok</legend>
      <Basics block={block} sites={sites} onChange={onChange} />
      {site && choosesGuests(block) && <GuestChooser guests={site.guests} guestIds={block.guestIds} guestTags={block.guestTags} emptyText={block.kind === 'history' ? CHART_OF_ALL : undefined} onChange={onChange} />}
      {site && block.kind === 'map' && <MapFraming site={site} block={block} canvas={canvas} onChange={onChange} />}
    </fieldset>
  )
}
