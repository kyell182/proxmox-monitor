// A list of tick boxes.

import { Tip } from '../shared/Tip'

interface CheckListProps<Key extends string> {
  legend: string
  /** With `help`, pointing at an option explains it. */
  options: { key: Key; label: string; help?: string }[]
  chosen: Key[]
  onChange: (chosen: Key[]) => void
}

export function CheckList<Key extends string>({ legend, options, chosen, onChange }: CheckListProps<Key>) {
  const toggle = (key: Key) => onChange(chosen.includes(key) ? chosen.filter((entry) => entry !== key) : [...chosen, key])
  return (
    <fieldset className="settings__checks">
      <legend>{legend}</legend>
      {options.map(({ key, label, help }) => {
        const option = (
          <label key={key} className="inline">
            <input type="checkbox" checked={chosen.includes(key)} onChange={() => toggle(key)} />
            {label}
          </label>
        )
        return help ? <Tip key={key} text={help} isFocusable={false}>{option}</Tip> : option
      })}
    </fieldset>
  )
}
