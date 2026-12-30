// The conversation with the assistant, with the question field below it.

import type { ReactNode } from 'react'
import './assistant.css'
import { LocationSelect } from './LocationSelect'
import { MessageList } from './MessageList'
import { QuestionForm } from './QuestionForm'
import type { AssistantState } from './useAssistant'
import type { LocationChoice } from './useLocationChoice'

interface Props extends AssistantState {
  where: LocationChoice
  /** Proposals to decide about right here, and ways to make something without asking. */
  placed?: { after: number; card: ReactNode }[]
  cards?: ReactNode
  cardsKey?: string
  shortcuts?: ReactNode
}

export function AssistantChat({ models, locations, choice, conversation, where, placed, cards, cardsKey, shortcuts }: Props) {
  const { messages, isBusy, status, ask, stop, reset } = conversation
  const send = (question: string) => {
    if (!isBusy) ask({ model: choice.model, location: where.location }, question)
  }

  return (
    <>
      <div className="assistant__choices">
        <LocationSelect locations={locations} {...where} />
        <select className="assistant__model" aria-label="Model" value={choice.model} disabled={models.length < 2}
          onChange={(event) => choice.choose(event.target.value)}>
          {models.map((name) => <option key={name}>{name}</option>)}
        </select>
        {messages.length > 0 && <button type="button" className="small quiet" disabled={isBusy} onClick={reset}>Nieuw gesprek</button>}
      </div>
      <MessageList messages={messages} status={status} onExample={send} placed={placed} cards={cards} cardsKey={cardsKey} shortcuts={shortcuts} />
      <QuestionForm isBusy={isBusy} onSend={send} onStop={stop} />
    </>
  )
}
