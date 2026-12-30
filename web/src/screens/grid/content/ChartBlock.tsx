// A block with a graph.

import { buildLines } from '../../../history/lines/buildLines'
import { buildSubjects, TOTAL } from '../../../history/lines/subjects'
import { METRICS } from '../../../history/metrics'
import { resolve, within } from '../../../history/period/period'
import { useHistory } from '../../../history/useHistory'
import type { Site } from '../../../sites/site'
import type { Block } from '../../screen'
import { choosesGuests, hasPicked } from '../blocks'
import { ChartFrame } from './ChartFrame'
import { MachineChart } from './MachineChart'

function TotalChart({ site, block }: { site: Site; block: Block }) {
  const metric = METRICS.find((entry) => entry.key === block.metric)!
  const shown = resolve({ preset: block.period }, Math.floor(Date.now() / 1000))
  const { points } = useHistory(site.id, shown.timeframe)
  const totals = within(points ?? [], shown.range)
  const lines = buildLines([TOTAL], buildSubjects(site, metric, totals), metric, { totals, lines: {} }, true)
  const last = totals[totals.length - 1]
  const missing = totals.length >= 2 ? null : points === null ? 'Laden…' : 'Nog geen metingen.'
  return (
    <ChartFrame metric={metric} period={block.period} lines={lines} shown={shown} missing={missing}>
      {last && <strong>{metric.quantities.map((quantity) => metric.format(Number(last[quantity.key as keyof typeof last] ?? 0))).join(' / ')}</strong>}
    </ChartFrame>
  )
}

/** One chart of a block: the whole location, or a line per picked machine. */
export function ChartBlock({ site, block }: { site: Site; block: Block }) {
  const perMachine = choosesGuests(block) && hasPicked(block)
  return perMachine ? <MachineChart site={site} block={block} /> : <TotalChart site={site} block={block} />
}
