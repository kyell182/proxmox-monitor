// The choices for how lines move.

import { DIRECTION_COLORS, MOTIONS, STEADY_CHOICES, type LineStyle, type Motion } from './lineStyle'

interface Props {
  style: LineStyle
  onChange: (wanted: Partial<LineStyle>) => void
}

function Colors({ style, onChange }: Props) {
  const isOwn = style.colorTo !== null || style.colorBack !== null
  return (
    <>
      <label>
        Kleur download
        <input type="color" value={style.colorTo ?? DIRECTION_COLORS.to} onChange={(event) => onChange({ colorTo: event.target.value })} />
      </label>
      <label>
        Kleur upload
        <input type="color" value={style.colorBack ?? DIRECTION_COLORS.back} onChange={(event) => onChange({ colorBack: event.target.value })} />
      </label>
      {isOwn && <button type="button" className="quiet small" onClick={() => onChange({ colorTo: null, colorBack: null })}>Standaardkleuren</button>}
    </>
  )
}

function Steady({ style, onChange }: Props) {
  return (
    <label>
      Blijft branden vanaf
      <select value={style.steadyMbps} onChange={(event) => onChange({ steadyMbps: Number(event.target.value) })}>
        {STEADY_CHOICES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select>
    </label>
  )
}

/** The choice of how lines move, on the map itself and in the settings of a screen. */
export function LineStyleFields({ style, onChange }: Props) {
  return (
    <>
      <label>
        Beweging op de lijnen
        <select value={style.motion} onChange={(event) => onChange({ motion: event.target.value as Motion })}>
          {MOTIONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>
      <label className="inline">
        <input type="checkbox" checked={style.arrival} onChange={(event) => onChange({ arrival: event.target.checked })} />
        Vak licht op bij verkeer
      </label>
      {style.arrival && <Steady style={style} onChange={onChange} />}
      <Colors style={style} onChange={onChange} />
    </>
  )
}
