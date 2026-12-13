import './tabs.css'

interface Props<Id extends string> {
  tabs: readonly { id: Id; label: string }[]
  active: Id
  onChoose: (tab: Id) => void
}

export function Tabs<Id extends string>({ tabs, active, onChoose }: Props<Id>) {
  return (
    <div className="tabs" role="tablist">
      {tabs.map(({ id, label }) => (
        <button key={id} type="button" role="tab" aria-selected={id === active} onClick={() => onChoose(id)}>{label}</button>
      ))}
    </div>
  )
}
