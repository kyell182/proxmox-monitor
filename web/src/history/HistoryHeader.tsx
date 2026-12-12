import { TIMEFRAMES, type Timeframe } from './history'
import { METRICS, type Metric } from './metrics'
import { LAYOUTS, type Layout } from './views/useLayout'

interface Option<Value> {
  value: Value
  label: string
}

interface SwitchProps<Value> {
  name: string
  options: Option<Value>[]
  chosen: Value | null
  onChoose: (value: Value) => void
}

function Switch<Value>({ name, options, chosen, onChoose }: SwitchProps<Value>) {
  return (
    <div className="actions" role="group" aria-label={name}>
      {options.map(({ value, label }) => (
        <button key={label} type="button" className={`small ${value === chosen ? 'outline-accent' : ''}`} aria-pressed={value === chosen} onClick={() => onChoose(value)}>{label}</button>
      ))}
    </div>
  )
}

const METRIC_OPTIONS = METRICS.map((metric) => ({ value: metric, label: metric.label }))

/** Null stands for an own period, which opens its form. */
const PERIOD_OPTIONS: Option<Timeframe | null>[] = [...TIMEFRAMES, { value: null, label: 'Eigen periode' }]

interface HistoryHeaderProps {
  metric: Metric
  onMetric: (metric: Metric) => void
  preset: Timeframe | null
  onPreset: (preset: Timeframe | null) => void
  layout: Layout
  onLayout: (layout: Layout) => void
  isFixed: boolean
}

export function HistoryHeader({ metric, onMetric, preset, onPreset, layout, onLayout, isFixed }: HistoryHeaderProps) {
  return (
    <div className="history-chart__head">
      <h2 id="history-title">Verloop</h2>
      <Switch name="Wat" options={METRIC_OPTIONS} chosen={metric} onChoose={onMetric} />
      <Switch name="Periode" options={PERIOD_OPTIONS} chosen={preset} onChoose={onPreset} />
      {!isFixed && <Switch name="Weergave van de grafiek" options={LAYOUTS} chosen={layout} onChoose={onLayout} />}
    </div>
  )
}
