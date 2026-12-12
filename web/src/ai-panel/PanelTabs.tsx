export type Tab = 'chat' | 'proposals'

interface Props {
  tabs: { id: Tab; label: string }[]
  active: Tab
  onChoose: (tab: Tab) => void
}

export function PanelTabs({ tabs, active, onChoose }: Props) {
  return (
    <div className="ai-panel__tabs" role="tablist">
      {tabs.map(({ id, label }) => (
        <button key={id} type="button" role="tab" aria-selected={id === active} onClick={() => onChoose(id)}>{label}</button>
      ))}
    </div>
  )
}
