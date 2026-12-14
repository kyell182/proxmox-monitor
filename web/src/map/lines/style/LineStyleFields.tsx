import { DIRECTION_COLORS, MOTIONS, type LineStyle, type Motion } from './lineStyle'

interface Props {
  style: LineStyle
  onChange: (wanted: Partial<LineStyle>) => void
}

function Colors({ style, onChange }: Props) {
  const isOwn = style.colorTo !== null || style.colorBack !== null
  return (
    <>
      <label>
        Kleur naar de machine
        <input type="color" value={style.colorTo ?? DIRECTION_COLORS.to} onChange={(event) => onChange({ colorTo: event.target.value })} />
      </label>
      <label>
        Kleur terug
        <input type="color" value={style.colorBack ?? DIRECTION_COLORS.back} onChange={(event) => onChange({ colorBack: event.target.value })} />
      </label>
      {isOwn && <button type="button" className="quiet small" onClick={() => onChange({ colorTo: null, colorBack: null })}>Standaardkleuren</button>}
    </>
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
        Vak licht op bij aankomst
      </label>
      <Colors style={style} onChange={onChange} />
    </>
  )
}
