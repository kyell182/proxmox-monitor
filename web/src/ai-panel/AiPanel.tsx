import { useState } from 'react'
import { AssistantChat } from '../assistant/AssistantChat'
import { useAssistant } from '../assistant/useAssistant'
import { useLocationChoice } from '../assistant/useLocationChoice'
import type { Kind } from '../create/createApi'
import { CreatePanel } from '../create/CreatePanel'
import { KINDS } from '../create/order'
import { ProposalCard } from '../proposals/ProposalCard'
import { ProposalList } from '../proposals/ProposalList'
import { useProposals } from '../proposals/useProposals'
import './aiPanel.css'
import { Tabs } from '../shared/Tabs'
import { usePanelSize } from './usePanelSize'
import { useRecentProposals } from './useRecentProposals'

type Tab = 'chat' | 'create' | 'proposals'

/**
 * The one button in the header for everything with AI: asking questions, making machines and deciding about
 * proposals. Each part is only there when the server offers it.
 */
export function AiPanel({ viewedSiteId = null }: { viewedSiteId?: string | null }) {
  const assistant = useAssistant()
  const where = useLocationChoice(assistant?.locations ?? [], viewedSiteId)
  const { proposals, error, accounts, decide } = useProposals()
  const recent = useRecentProposals(proposals)
  const [isOpen, setIsOpen] = useState(false)
  const [chosen, setChosen] = useState<Tab>('chat')
  const [kind, setKind] = useState<Kind>('vm')
  const { isLarge, toggleSize } = usePanelSize()
  if (!assistant && !proposals) return null

  const waiting = proposals?.filter((proposal) => proposal.state === 'waiting').length ?? 0
  const counted = waiting > 0 ? ` (${waiting})` : ''
  const tabs: { id: Tab; label: string }[] = [
    ...(assistant ? [{ id: 'chat' as const, label: 'Vragen' }] : []),
    ...(proposals ? [{ id: 'create' as const, label: 'Nieuw' }, { id: 'proposals' as const, label: `Voorstellen${counted}` }] : []),
  ]
  const active = tabs.some((tab) => tab.id === chosen) ? chosen : assistant ? 'chat' : 'proposals'

  function make(wanted: Kind) {
    setKind(wanted)
    setChosen('create')
  }

  const cards = recent.map((proposal) => <ProposalCard key={proposal.id} proposal={proposal} accounts={accounts[proposal.id]} onDecide={decide} />)
  const shortcuts = proposals && KINDS.map((one) => (
    <button key={one.kind} type="button" className="small" onClick={() => make(one.kind)}>+ {one.label}</button>
  ))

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
          {active === 'chat' && assistant && (
            <AssistantChat {...assistant} where={where} shortcuts={shortcuts}
              cards={cards.length > 0 && <>{error && <p className="proposal__warning">{error}</p>}{cards}</>}
              cardsKey={recent.map((proposal) => `${proposal.id}${proposal.state}`).join()} />
          )}
          {active === 'create' && <CreatePanel kind={kind} onProposed={() => setChosen(assistant ? 'chat' : 'proposals')} />}
          {active === 'proposals' && proposals && <ProposalList proposals={proposals} error={error} accounts={accounts} decide={decide} />}
        </aside>
      )}
    </>
  )
}
