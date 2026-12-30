// The keyboard layout of a new VM.

const LAYOUTS = [
  { code: 'be', label: 'Belgisch (azerty)' },
  { code: 'fr', label: 'Frans (azerty)' },
  { code: 'nl', label: 'Nederlands (qwerty)' },
  { code: 'us', label: 'Amerikaans (qwerty)' },
  { code: 'gb', label: 'Brits (qwerty)' },
  { code: 'de', label: 'Duits (qwertz)' },
]

/** The layout of the console and, when there is one, the desktop. */
export function KeyboardField({ value, onChange }: { value: string; onChange: (layout: string) => void }) {
  return (
    <label>
      Toetsenbord
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        {LAYOUTS.map((layout) => <option key={layout.code} value={layout.code}>{layout.label}</option>)}
        <option value="">zoals het beeld</option>
      </select>
    </label>
  )
}
