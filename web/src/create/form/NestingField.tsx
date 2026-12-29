/** On by default: newer systems need it. A school or company with stricter rules can turn it off. */
export function NestingField({ isOn, onChange }: { isOn: boolean; onChange: (isOn: boolean) => void }) {
  return (
    <>
      <label className="create__check">
        <input type="checkbox" checked={isOn} onChange={(event) => onChange(event.target.checked)} />
        Nesting aan (nodig voor Docker en nieuwere systemen)
      </label>
      {!isOn && <p className="proposal__warning">Zonder nesting werken nieuwere systemen zoals Debian 13 niet goed en draait Docker niet.</p>}
    </>
  )
}
