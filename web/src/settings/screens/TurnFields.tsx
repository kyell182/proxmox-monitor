import { useState } from 'react'
import { DEFAULT_SECONDS, TURN_SECONDS, type ScreenSettings } from '../../screens/screen'

/** Any number of seconds; the form only hears of it once it is one that can be used. */
function Seconds({ label, value, onChange }: { label: string; value: number; onChange: (seconds: number) => void }) {
  const [typed, setTyped] = useState(String(value))
  const type = (text: string) => {
    setTyped(text)
    const seconds = Number(text)
    if (Number.isInteger(seconds) && seconds >= TURN_SECONDS.least && seconds <= TURN_SECONDS.most) onChange(seconds)
  }
  return (
    <label>
      {label}
      <input type="number" required min={TURN_SECONDS.least} max={TURN_SECONDS.most} value={typed} onChange={(event) => type(event.target.value)} />
    </label>
  )
}

interface TurnFieldsProps {
  fields: ScreenSettings
  /** Pages arranged by hand always take turns. */
  isArranged: boolean
  onChange: (changes: Partial<ScreenSettings>) => void
}

/** Whether a screen turns through its pages, and how long each stays. */
export function TurnFields({ fields, isArranged, onChange }: TurnFieldsProps) {
  const seconds = fields.rotateSeconds || DEFAULT_SECONDS
  const setSeconds = (rotateSeconds: number) => onChange({ rotateSeconds })
  if (isArranged) return <Seconds label="Wisselen na (seconden)" value={seconds} onChange={setSeconds} />
  return (
    <>
      <label>
        Wisselen
        <select value={fields.rotateSeconds > 0 ? 'turns' : 'all'} onChange={(event) => setSeconds(event.target.value === 'turns' ? DEFAULT_SECONDS : 0)}>
          <option value="all">Alles tegelijk</option>
          <option value="turns">Om de beurt</option>
        </select>
      </label>
      {fields.rotateSeconds > 0 && <Seconds label="Wisselen na (seconden)" value={seconds} onChange={setSeconds} />}
    </>
  )
}
