import { lineClass, seriesStyle, type ChartLine } from '../../../history/chart/chartLine'
import { buildLines } from '../../../history/lines/buildLines'
import { buildSubjects } from '../../../history/lines/subjects'
import { useLines } from '../../../history/lines/useLines'
import { METRICS, type Metric } from '../../../history/metrics'
import { linesWithin, resolve } from '../../../history/period/period'
import type { Site } from '../../../sites/site'
import type { Block } from '../../screen'
import { chosenGuests } from '../blocks'
import { ChartFrame } from './ChartFrame'

/** More lines than this cannot be told apart from across a room. */
export const MOST_MACHINE_LINES = 8

/** The name of each machine in the colour of its line, with its latest figures. */
function Legend({ lines, metric, names }: { lines: ChartLine[]; metric: Metric; names: string[] }) {
  const latest = (slot: number) =>
    lines.filter((line) => line.slot === slot && line.samples.length > 0).map((line) => metric.format(line.samples[line.samples.length - 1].value)).join(' / ')
  return (
    <span className="screen-tile-chart__legend">
      {names.map((name, slot) => (
        <span key={name} className={lineClass('history-chart__key', { slot, isDashed: false })} style={seriesStyle(slot)}>{name} {latest(slot)}</span>
      ))}
    </span>
  )
}

export function MachineChart({ site, block }: { site: Site; block: Block }) {
  const metric = METRICS.find((entry) => entry.key === block.metric)!
  const shown = resolve({ preset: block.period }, Math.floor(Date.now() / 1000))
  const picked = chosenGuests(site, block)
  const guests = picked.slice(0, MOST_MACHINE_LINES)
  const ids = guests.map((guest) => guest.id)
  const { lines: measured, isLoading } = useLines(site.id, shown.timeframe, ids)
  const lines = buildLines(ids, buildSubjects(site, metric, []), metric, { totals: [], lines: linesWithin(measured, shown.range) })
  const hasDrawing = lines.some((line) => line.samples.length >= 2)
  const missing = hasDrawing ? null : isLoading ? 'Laden…' : 'Nog geen metingen.'
  return (
    <ChartFrame metric={metric} period={block.period} lines={lines} shown={shown} missing={missing}>
      <Legend lines={lines} metric={metric} names={guests.map((guest) => guest.name)} />
      {picked.length > guests.length && <span className="muted">+ {picked.length - guests.length} niet getoond</span>}
    </ChartFrame>
  )
}
