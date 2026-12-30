// All lines together in one graph.

import type { Site } from '../../sites/site'
import { Plot, scaleMax } from '../chart/Plot'
import { DownloadButton } from '../export/DownloadButton'
import type { HistoryPoint } from '../history'
import { FigureHelp } from './FigureHelp'
import { buildLines } from '../lines/buildLines'
import { LineSummary } from '../lines/summary/LineSummary'
import { LineToggles } from '../lines/pick/LineToggles'
import { buildSubjects, EXTRA, TOTAL } from '../lines/subjects'
import { useLines } from '../lines/useLines'
import { useSelection } from '../lines/pick/useSelection'
import type { Metric } from '../metrics'
import { linesWithin, type Shown } from '../period/period'

export interface HistoryFigureProps {
  site: Site
  metric: Metric
  shown: Shown
  /** Already cut to the period on screen. */
  totals: HistoryPoint[]
  /** A screen has no buttons and always shows the total. */
  isFixed: boolean
}

/** One chart with the chosen lines together. */
export function HistoryFigure({ site, metric, shown, totals, isFixed }: HistoryFigureProps) {
  // With one server, its line would be the total once more.
  const subjects = buildSubjects(site, metric, totals).filter((subject) => subject.group !== 'node' || site.nodes.length > 1)
  const { slots, toggle, setMany } = useSelection(`${site.id}:${metric.key}`, subjects.map((subject) => subject.id), isFixed)
  const asked = slots.filter((id): id is string => id !== null && id !== TOTAL && id !== EXTRA)
  const { lines, isLoading, hasFailed } = useLines(site.id, shown.timeframe, asked)
  const drawn = buildLines(slots, subjects, metric, { totals, lines: linesWithin(lines, shown.range) }, true)
  return (
    <>
      {!isFixed && <LineToggles subjects={subjects} slots={slots} onToggle={toggle} onSetMany={setMany} />}
      {hasFailed && <p className="muted">De lijnen per server of machine konden niet worden opgehaald.</p>}
      <LineSummary lines={drawn} metric={metric} isLoading={isLoading} />
      {metric.note && <p className="muted history-chart__note">{metric.note}</p>}
      <FigureHelp texts={[
        drawn.some((line) => line.share) && 'Een lijn van een server, machine of opslag is zijn deel van het totaal van deze locatie, dus nooit hoger dan Totaal.',
        drawn.some((line) => line.key.startsWith(`${EXTRA}:`)) && metric.extra?.help,
      ]} />
      <Plot metric={metric} lines={drawn} shown={shown} max={scaleMax(metric, drawn)} label={`${metric.label}, ${shown.name}`} />
      {!isFixed && <DownloadButton siteName={site.name} metric={metric} lines={drawn} />}
    </>
  )
}
