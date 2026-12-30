// The window for everything with AI.

import { useEffect, useState } from 'react'
import { AssistantChat } from '../assistant/AssistantChat'
import { useAssistant } from '../assistant/useAssistant'
import { useLocationChoice } from '../assistant/useLocationChoice'
import type { Kind, Order } from '../create/createApi'
import { CreatePanel } from '../create/CreatePanel'
import { KINDS } from '../create/order'
import { SendingCard } from '../create/sending/SendingCard'
import { useSending } from '../create/sending/useSending'
import { ProposalCard } from '../proposals/card/ProposalCard'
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
  const { proposals, error, accounts, decide, refresh } = useProposals()
  const recent = useRecentProposals(proposals, assistant?.conversation.messages.length ?? 0)
  const [isOpen, setIsOpen] = useState(false)
  const [chosen, setChosen] = useState<Tab>('chat')
  const [kind, setKind] = useState<Kind>('vm')
  const { isLarge, toggleSize } = usePanelSize()
  const { sending, send, clear } = useSending(refresh)
  // A refused form, on its way back to be corrected.
  const [refused, setRefused] = useState<{ order: Order; location: string }>()
  const isAnswering = assistant?.conversation.isBusy
  // Right after an answer, so that what the assistant prepared shows at once.
  useEffect(() => {
    if (!isAnswering) refresh()
  }, [isAnswering, refresh])
  if (!assistant && !proposals) return null

  const waiting = proposals?.filter((proposal) => proposal.state === 'waiting').length ?? 0
  const counted = waiting > 0 ? ` (${waiting})` : ''
  const tabs: { id: Tab; label: string }[] = [
    ...(assistant ? [{ id: 'chat' as const, label: 'Vragen' }] : []),
    ...(proposals ? [{ id: 'create' as const, label: 'Nieuw' }] : []),
    // With an assistant the cards are in the conversation, and the list of all of them is only history.
    ...(proposals && !assistant ? [{ id: 'proposals' as const, label: `Voorstellen${counted}` }] : []),
  ]
  const isHistory = chosen === 'proposals' && Boolean(proposals)
  const active: Tab = isHistory || tabs.some((tab) => tab.id === chosen) ? chosen : assistant ? 'chat' : 'proposals'

  function make(wanted: Kind) {
    setKind(wanted)
    setRefused(undefined)
    setChosen('create')
  }

  function submit(order: Order, location: string) {
    setRefused(undefined)
    setChosen(assistant ? 'chat' : 'proposals')
    send(order, location)
  }

  function retry(order: Order, location: string) {
    setRefused({ order, location })
    setKind(order.kind)
    setChosen('create')
    clear()
  }

  const pending = sending && <SendingCard sending={sending} onRetry={() => retry(sending.order, sending.location)} onClose={clear} />

  const placed = recent.map(({ proposal, after }) => ({
    after,
    card: <ProposalCard key={proposal.id} proposal={proposal} accounts={accounts[proposal.id]} onDecide={decide} />,
  }))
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
              {assistant && proposals && (
                <button className="small quiet" aria-pressed={active === 'proposals'} onClick={() => setChosen(active === 'proposals' ? 'chat' : 'proposals')}>Geschiedenis</button>
              )}
              <button className="small quiet" aria-pressed={isLarge} onClick={toggleSize}>{isLarge ? 'Kleiner' : 'Groter'}</button>
              <button className="small quiet" onClick={() => setIsOpen(false)}>Sluiten</button>
            </span>
          </header>
          {active === 'chat' && assistant && (
            <AssistantChat {...assistant} where={where} shortcuts={shortcuts}
              placed={placed}
              cards={(error || pending) && <>{error && <p className="proposal__warning">{error}</p>}{pending}</>}
              cardsKey={`${recent.map(({ proposal }) => `${proposal.id}${proposal.state}`).join()}${sending?.error}`} />
          )}
          {active === 'create' && <CreatePanel kind={kind} initial={refused?.order} initialLocation={refused?.location} onSubmit={submit} />}
          {active === 'proposals' && !assistant && pending}
          {active === 'proposals' && proposals && <ProposalList proposals={proposals} error={error} accounts={accounts} decide={decide} />}
        </aside>
      )}
    </>
  )
}
