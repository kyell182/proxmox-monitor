import type { Site } from '../../sites/site'
import { Plot, scaleMax } from '../chart/Plot'
import { DownloadButton } from '../export/DownloadButton'
import type { HistoryPoint } from '../history'
import { buildLines } from '../lines/buildLines'
import { busiestFirst } from '../lines/crowd'
import { LineSummary } from '../lines/LineSummary'
import { LineToggles } from '../lines/LineToggles'
import { buildSubjects, EXTRA, TOTAL } from '../lines/subjects'
import { useLines } from '../lines/useLines'
import { useSelection } from '../lines/useSelection'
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
  const subjects = buildSubjects(site, metric, totals)
  const { slots, toggle } = useSelection(`${site.id}:${metric.key}`, subjects.map((subject) => subject.id), isFixed)
  const asked = slots.filter((id): id is string => id !== null && id !== TOTAL && id !== EXTRA)
  const { lines, isLoading, hasFailed } = useLines(site.id, shown.timeframe, asked)
  const drawn = buildLines(slots, subjects, metric, { totals, lines: linesWithin(lines, shown.range) }, true)
  return (
    <>
      {!isFixed && <LineToggles subjects={busiestFirst(subjects, site, metric.key)} slots={slots} onToggle={toggle} />}
      {hasFailed && <p className="muted">De lijnen per server of machine konden niet worden opgehaald.</p>}
      <LineSummary lines={drawn} metric={metric} isLoading={isLoading} />
      {metric.note && <p className="muted history-chart__note">{metric.note}</p>}
      {drawn.some((line) => line.share) && <p className="muted history-chart__note">Elke lijn is het deel van het totaal van deze locatie, dus nooit hoger dan Totaal.</p>}
      <Plot metric={metric} lines={drawn} shown={shown} max={scaleMax(metric, drawn)} label={`${metric.label}, ${shown.name}`} />
      {!isFixed && <DownloadButton siteName={site.name} metric={metric} lines={drawn} />}
    </>
  )
}
