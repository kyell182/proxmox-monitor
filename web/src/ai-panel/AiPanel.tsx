import { useState } from 'react'
import { AssistantChat } from '../assistant/AssistantChat'
import { useAssistant } from '../assistant/useAssistant'
import { useLocationChoice } from '../assistant/useLocationChoice'
import { ProposalList } from '../proposals/ProposalList'
import { useProposals } from '../proposals/useProposals'
import './aiPanel.css'
import { Tabs } from '../shared/Tabs'
import { usePanelSize } from './usePanelSize'

type Tab = 'chat' | 'proposals'

/**
 * The one button in the header for everything with AI: asking questions and deciding about proposals.
 * Each part is only there when the server offers it.
 */
export function AiPanel({ viewedSiteId = null }: { viewedSiteId?: string | null }) {
  const assistant = useAssistant()
  const where = useLocationChoice(assistant?.locations ?? [], viewedSiteId)
  const { proposals, error, decide } = useProposals()
  const [isOpen, setIsOpen] = useState(false)
  const [chosen, setChosen] = useState<Tab>('chat')
  const { isLarge, toggleSize } = usePanelSize()
  if (!assistant && !proposals) return null

  const waiting = proposals?.filter((proposal) => proposal.state === 'waiting').length ?? 0
  const counted = waiting > 0 ? ` (${waiting})` : ''
  const active: Tab = !assistant ? 'proposals' : !proposals ? 'chat' : chosen
  const tabs: { id: Tab; label: string }[] = [
    ...(assistant ? [{ id: 'chat' as const, label: 'Vragen' }] : []),
    ...(proposals ? [{ id: 'proposals' as const, label: `Voorstellen${counted}` }] : []),
  ]

  return (
    <>
      <button className={waiting ? 'small outline-accent' : 'small'} aria-expanded={isOpen} onClick={() => setIsOpen(!isOpen)}>
        {assistant ? 'Assistent' : 'Voorstellen'}{counted}
      </button>
      {isOpen && (
        <aside className={`ai-panel card ${isLarge ? 'ai-panel--large' : ''}`} aria-label="Assistent">
          <header className="ai-panel__header">
            <Tabs tabs={tabs} active={active} onChoose={setChosen} />
            <span className="actions">
              <button className="small quiet" aria-pressed={isLarge} onClick={toggleSize}>{isLarge ? 'Kleiner' : 'Groter'}</button>
              <button className="small quiet" onClick={() => setIsOpen(false)}>Sluiten</button>
            </span>
          </header>
          {active === 'chat' && assistant && <AssistantChat {...assistant} where={where} />}
          {active === 'proposals' && proposals && <ProposalList proposals={proposals} error={error} decide={decide} />}
        </aside>
      )}
    </>
  )
}
