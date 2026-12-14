import { useState } from 'react'
import type { Site } from '../sites/site'
import type { ChartRange } from './chart/chartGeometry'
import { ChartSync } from './chart/ChartSync'
import { HistoryHeader } from './HistoryHeader'
import { describeCapacity } from './lines/subjects'
import { METRICS, type Metric, type MetricKey } from './metrics'
import { CustomPeriod } from './period/CustomPeriod'
import { describeStep, resolve, within } from './period/period'
import { PeriodBar } from './period/PeriodBar'
import { usePeriod } from './period/usePeriod'
import type { Timeframe } from './history'
import { useHistory } from './useHistory'
import { HistoryFigure } from './views/HistoryFigure'
import { SeparateFigures } from './views/SeparateFigures'
import { useLayout } from './views/useLayout'
import './history.css'
import './controls.css'
import './period/period.css'

/** The period, its measurements and whether the form for an own period is open. */
function useShownHistory(siteId: string, startPeriod?: Timeframe) {
  const period = usePeriod(startPeriod)
  const [isChoosing, setIsChoosing] = useState(false)
  const shown = resolve(period.choice, Math.floor(Date.now() / 1000))
  const { points, hasFailed } = useHistory(siteId, shown.timeframe)
  const totals = within(points ?? [], shown.range)
  return { period, shown, totals, hasFailed, isLoading: points === null, isChoosing, setIsChoosing }
}

function emptyText(hasFailed: boolean, isLoading: boolean): string {
  if (hasFailed) return 'Geschiedenis kon niet worden opgehaald.'
  return isLoading ? 'Laden…' : 'Proxmox heeft hier nog geen metingen van in deze periode.'
}

interface HistoryChartProps {
  site: Site
  /** For a screen, which nobody operates. */
  isFixed?: boolean
  metricKey?: MetricKey
  /** The period it starts with; a screen has no other. */
  startPeriod?: Timeframe
}

export function HistoryChart({ site, isFixed = false, metricKey, startPeriod }: HistoryChartProps) {
  const [metric, setMetric] = useState<Metric>(METRICS.find((entry) => entry.key === metricKey) ?? METRICS[0])
  const [layout, setLayout] = useLayout(isFixed)
  const { period, shown, totals, hasFailed, isLoading, isChoosing, setIsChoosing } = useShownHistory(site.id, startPeriod)
  const Figures = layout === 'separate' ? SeparateFigures : HistoryFigure
  const capacity = describeCapacity(site, metric.key)
  const preset = 'preset' in period.choice && !isChoosing ? period.choice.preset : null
  const zoom = (custom: ChartRange) => {
    period.zoom({ custom })
    setIsChoosing(false)
  }
  return (
    <section className={`card history-chart history-chart--${metric.key}`} aria-labelledby="history-title">
      <HistoryHeader metric={metric} onMetric={setMetric} layout={layout} onLayout={setLayout} isFixed={isFixed} preset={preset}
        onPreset={(value) => { setIsChoosing(value === null); if (value) period.choose({ preset: value }) }} />
      {isChoosing && <CustomPeriod initial={shown.range} onChoose={(custom) => { period.choose({ custom }); setIsChoosing(false) }} />}
      <div className="history-chart__bar">
        {!isFixed && <PeriodBar shown={shown} step={describeStep(totals)} canGoBack={period.canGoBack} onBack={period.back} onZoom={zoom} />}
        {capacity && <p className="muted history-chart__capacity">{capacity}</p>}
      </div>
      <ChartSync onZoom={isFixed ? undefined : zoom}>
        {totals.length >= 2 ? <Figures key={`${site.id}:${metric.key}`} site={site} metric={metric} shown={shown} totals={totals} isFixed={isFixed} /> : <p className="muted">{emptyText(hasFailed, isLoading)}</p>}
      </ChartSync>
    </section>
  )
}
