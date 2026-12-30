// The choices for a screen.

import type { ReactNode } from 'react'
import { TIMEFRAMES, type Timeframe } from '../../history/history'
import { DEFAULT_LINE_STYLE } from '../../map/lines/style/lineStyle'
import { LineStyleFields } from '../../map/lines/style/LineStyleFields'
import { CANVASES, FULL_HD, type CanvasKey } from '../../screens/grid/canvas'
import { PANELS, type ScreenSettings } from '../../screens/screen'
import { PALETTES } from '../../shell/palettes'
import { CheckList } from '../CheckList'
import { TurnFields } from './TurnFields'

const ZOOMS = [100, 125, 150, 200]
const MARGINS = [0, 2, 3, 5, 8]

interface ScreenFieldsProps {
  fields: ScreenSettings
  locations: { id: string; name: string }[]
  onChange: (changes: Partial<ScreenSettings>) => void
  /** Arranged by hand: what is shown is then chosen per block. */
  isArranged?: boolean
  /** Shown under the name. */
  children?: ReactNode
}

function Colours({ fields, onChange }: Omit<ScreenFieldsProps, 'locations'>) {
  return (
    <>
      <label>
        Licht of donker
        <select value={fields.theme} onChange={(event) => onChange({ theme: event.target.value as ScreenSettings['theme'] })}>
          <option value="dark">Donker</option>
          <option value="light">Licht</option>
        </select>
      </label>
      <label>
        Kleurthema
        <select value={fields.palette} onChange={(event) => onChange({ palette: event.target.value as ScreenSettings['palette'] })}>
          {PALETTES.map(({ key, label }) => <option key={key} value={key}>{label}</option>)}
        </select>
      </label>
    </>
  )
}

function Period({ fields, onChange }: Omit<ScreenFieldsProps, 'locations'>) {
  return (
    <label>
      Grafieken over
      <select value={fields.historyPeriod ?? 'day'} onChange={(event) => onChange({ historyPeriod: event.target.value as Timeframe })}>
        {TIMEFRAMES.map(({ value, label }) => <option key={value} value={value}>Laatste {label.toLowerCase()}</option>)}
      </select>
    </label>
  )
}

function Zoom({ fields, onChange }: Omit<ScreenFieldsProps, 'locations'>) {
  return (
    <label>
      Grootte
      <select value={fields.zoomPercent} onChange={(event) => onChange({ zoomPercent: Number(event.target.value) })}>
        {ZOOMS.map((zoom) => <option key={zoom} value={zoom}>{zoom}%</option>)}
      </select>
    </label>
  )
}

function Canvas({ fields, onChange }: Omit<ScreenFieldsProps, 'locations'>) {
  return (
    <label>
      Voor welk scherm
      <select value={fields.canvas ?? FULL_HD} onChange={(event) => onChange({ canvas: event.target.value as CanvasKey })}>
        {CANVASES.map(({ key, label }) => <option key={key} value={key}>{label}</option>)}
      </select>
    </label>
  )
}

function Margin({ fields, onChange }: Omit<ScreenFieldsProps, 'locations'>) {
  return (
    <label>
      Rand vrijhouden
      {/* For a tv that cuts off the edges of its picture. */}
      <select value={fields.marginPercent ?? 0} onChange={(event) => onChange({ marginPercent: Number(event.target.value) })}>
        {MARGINS.map((margin) => <option key={margin} value={margin}>{margin ? `${margin}%` : 'Geen'}</option>)}
      </select>
    </label>
  )
}

function Lines({ fields, onChange }: Omit<ScreenFieldsProps, 'locations'>) {
  const style = fields.lineStyle ?? DEFAULT_LINE_STYLE
  return <LineStyleFields style={style} onChange={(wanted) => onChange({ lineStyle: { ...style, ...wanted } })} />
}

function Display({ fields, onChange, isArranged }: Omit<ScreenFieldsProps, 'locations'>) {
  return (
    <div className="form-grid">
      <TurnFields fields={fields} isArranged={Boolean(isArranged)} onChange={onChange} />
      {isArranged ? <Canvas fields={fields} onChange={onChange} /> : <Zoom fields={fields} onChange={onChange} />}
      {!isArranged && fields.panels.includes('history') && <Period fields={fields} onChange={onChange} />}
      <Colours fields={fields} onChange={onChange} />
      <Margin fields={fields} onChange={onChange} />
      {(isArranged || fields.panels.includes('map')) && <Lines fields={fields} onChange={onChange} />}
    </div>
  )
}

export function ScreenFields({ fields, locations, onChange, isArranged = false, children }: ScreenFieldsProps) {
  return (
    <>
      <label>Naam<input required maxLength={60} value={fields.name} placeholder="Tv in de gang" onChange={(event) => onChange({ name: event.target.value })} /></label>
      {children}
      {!isArranged && (
        <>
          <CheckList legend="Wat staat erop" options={PANELS} chosen={fields.panels} onChange={(panels) => onChange({ panels })} />
          <CheckList
            legend="Welke locaties (niets aangevinkt = allemaal)"
            options={locations.map((location) => ({ key: location.id, label: location.name }))}
            chosen={fields.siteIds}
            onChange={(siteIds) => onChange({ siteIds })}
          />
        </>
      )}
      <Display fields={fields} onChange={onChange} isArranged={isArranged} />
      <label className="inline">
        <input type="checkbox" checked={fields.showPageNumber !== false} onChange={(event) => onChange({ showPageNumber: event.target.checked })} />
        Paginanummer tonen (“2 van 3”)
      </label>
    </>
  )
}
