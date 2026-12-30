import { useState } from 'react'
import { Plot, scaleMax } from '../chart/Plot'
import type { ChartLine } from '../chart/chartLine'
import { compareRow, sortRows, type Sorting } from '../compare/compareRows'
import { nextSorting } from '../../shared/sorting/sorting'
import { CompareTable } from '../compare/CompareTable'
import { FigureHelp } from './FigureHelp'
import type { HistoryFigureProps } from './HistoryFigure'
import { buildLines } from '../lines/buildLines'
import { CROWD, matching } from '../lines/pick/crowd'
import { useSteadyOrder } from '../lines/pick/useSteadyOrder'
import { DownloadButton } from '../export/DownloadButton'
import { LineSummary } from '../lines/summary/LineSummary'
import { SearchField } from '../lines/pick/SearchField'
import { buildSubjects, TOTAL, type Subject } from '../lines/subjects'
import { useLines } from '../lines/useLines'
import { linesWithin } from '../period/period'

/** Every server, guest or storage that gets a chart of its own; one server is the same as the total. */
function partsOf(subjects: Subject[], serverCount: number): Subject[] {
  return subjects.filter((subject) => subject.group !== 'total' && subject.group !== 'extra' && (subject.group !== 'node' || serverCount > 1))
}

type SmallProps = Pick<HistoryFigureProps, 'metric' | 'shown'> & {
  name: string
  lines: ChartLine[]
  max: number
  isLoading: boolean
}

function SmallFigure({ name, metric, shown, lines, max, isLoading }: SmallProps) {
  return (
    <figure className="history-chart__small" aria-label={name}>
      <LineSummary lines={lines} metric={metric} isLoading={isLoading} />
      <Plot metric={metric} lines={lines} shown={shown} max={max} label={`${metric.label} van ${name}, ${shown.name}`} />
    </figure>
  )
}

/** The total on top, and under it one chart per part, all on the same scale so they can be compared. */
export function SeparateFigures({ site, metric, shown, totals }: HistoryFigureProps) {
  const [shownCount, setShownCount] = useState(CROWD)
  const [query, setQuery] = useState('')
  const [sorting, setSorting] = useState<Sorting>({ column: 'average', isReversed: false })
  const subjects = buildSubjects(site, metric, totals)
  // Every chart is one question to Proxmox, so a big location shows them a handful at a time, the busiest first.
  const all = useSteadyOrder(partsOf(subjects, site.nodes.length), site, metric.key)
  const parts = matching(all, query)
  const visible = parts.slice(0, shownCount)
  const { lines, isLoading, hasFailed } = useLines(site.id, shown.timeframe, visible.map((part) => part.id))
  const measured = { totals, lines: linesWithin(lines, shown.range) }
  const linesOf = (id: string) => buildLines([id], subjects, metric, measured)
  const sharedMax = scaleMax(metric, visible.flatMap((part) => linesOf(part.id)))
  const total = linesOf(TOTAL)
  const rows = sortRows(visible.map((part) => compareRow(part.id, part.label, linesOf(part.id))), sorting)
  return (
    <>
      {metric.note && <p className="muted history-chart__note">{metric.note}</p>}
      {hasFailed && <p className="muted">De grafieken per server of machine konden niet worden opgehaald.</p>}
      <SmallFigure name="Totaal" metric={metric} shown={shown} lines={total} max={scaleMax(metric, total)} isLoading={false} />
      {all.length > CROWD && (
        <div className="history-crowd">
          <SearchField value={query} onChange={setQuery} count={all.length} />
          <p className="muted">{visible.length} van {parts.length} in beeld, de drukste van dit moment eerst.</p>
        </div>
      )}
      {rows.length > 1 && <CompareTable rows={rows} metric={metric} sorting={sorting} onSort={(column) => setSorting(nextSorting(sorting, column))} />}
      <FigureHelp texts={[total.some((line) => line.bytes || line.units) && 'Elke kleine grafiek toont het onderdeel zelf, niet zijn deel van het totaal. Daardoor kan er een hoger staan dan het totaal.', rows.length > 1 && 'Klik op een kolomnaam om te sorteren; nog eens klikken draait de volgorde om.']} />
      <div className="history-chart__grid-of-small">
        {rows.map((row) => (
          <SmallFigure key={row.id} name={row.name} metric={metric} shown={shown} lines={linesOf(row.id)} max={sharedMax} isLoading={isLoading} />
        ))}
      </div>
      {parts.length > visible.length && <button className="small" onClick={() => setShownCount(shownCount + CROWD)}>Meer tonen ({parts.length - visible.length})</button>}
      <DownloadButton siteName={site.name} metric={metric} lines={[TOTAL, ...rows.map((row) => row.id)].flatMap(linesOf)} />
    </>
  )
}
