import { useState } from 'react'
import type { Site } from '../sites/site'
import type { ChartRange } from './chart/chartGeometry'
import { ChartSync } from './chart/ChartSync'
import { HistoryHeader } from './HistoryHeader'
import { describeCapacity } from './lines/subjects'
import { METRICS, type Metric } from './metrics'
import { CustomPeriod } from './period/CustomPeriod'
import { describeStep, resolve, within } from './period/period'
import { PeriodBar } from './period/PeriodBar'
import { usePeriod } from './period/usePeriod'
import { useHistory } from './useHistory'
import { HistoryFigure } from './views/HistoryFigure'
import { SeparateFigures } from './views/SeparateFigures'
import { useLayout } from './views/useLayout'
import './history.css'
import './controls.css'
import './period/period.css'

/** The period, its measurements and whether the form for an own period is open. */
function useShownHistory(siteId: string) {
  const period = usePeriod()
  const [isChoosing, setIsChoosing] = useState(false)
  const shown = resolve(period.choice, Math.floor(Date.now() / 1000))
  const { points, hasFailed } = useHistory(siteId, shown.timeframe)
  const totals = within(points ?? [], shown.range)
  return { period, shown, totals, hasFailed, isChoosing, setIsChoosing }
}

function emptyText(hasFailed: boolean): string {
  return hasFailed ? 'Geschiedenis kon niet worden opgehaald.' : 'Proxmox heeft hier nog geen metingen van in deze periode.'
}

export function HistoryChart({ site, isFixed = false }: { site: Site; isFixed?: boolean }) {
  const [metric, setMetric] = useState<Metric>(METRICS[0])
  const [layout, setLayout] = useLayout(isFixed)
  const { period, shown, totals, hasFailed, isChoosing, setIsChoosing } = useShownHistory(site.id)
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
        {totals.length >= 2 ? <Figures key={`${site.id}:${metric.key}`} site={site} metric={metric} shown={shown} totals={totals} isFixed={isFixed} /> : <p className="muted">{emptyText(hasFailed)}</p>}
      </ChartSync>
    </section>
  )
}
