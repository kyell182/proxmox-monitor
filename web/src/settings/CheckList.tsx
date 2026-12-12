interface CheckListProps<Key extends string> {
  legend: string
  options: { key: Key; label: string }[]
  chosen: Key[]
  onChange: (chosen: Key[]) => void
}

export function CheckList<Key extends string>({ legend, options, chosen, onChange }: CheckListProps<Key>) {
  const toggle = (key: Key) => onChange(chosen.includes(key) ? chosen.filter((entry) => entry !== key) : [...chosen, key])
  return (
    <fieldset className="settings__checks">
      <legend>{legend}</legend>
      {options.map(({ key, label }) => (
        <label key={key} className="inline">
          <input type="checkbox" checked={chosen.includes(key)} onChange={() => toggle(key)} />
          {label}
        </label>
      ))}
    </fieldset>
  )
}
