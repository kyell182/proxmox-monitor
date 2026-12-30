// The messages of the conversation, with the cards between them.

import { Fragment, type ReactNode } from 'react'
import { AnswerText } from './answer/AnswerText'
import './answer/answer.css'
import type { Message } from './assistantApi'
import { useFollowBottom } from './useFollowBottom'

const EXAMPLES = ['Is er iets mis?', 'Welke machines staan uit?', 'Hoe gaat het met de schijven?']

interface Props {
  messages: Message[]
  status: string
  onExample: (question: string) => void
  /** Cards that stand at their own place in the conversation. */
  placed?: { after: number; card: ReactNode }[]
  /** What comes at the very end. */
  cards?: ReactNode
  /** Changes when a card does, to scroll along. */
  cardsKey?: string
  shortcuts?: ReactNode
}

function Examples({ onExample, shortcuts }: Pick<Props, 'onExample' | 'shortcuts'>) {
  return (
    <div className="assistant__examples">
      {shortcuts && (
        <>
          <p className="muted">Iets aanmaken:</p>
          <div className="actions">{shortcuts}</div>
        </>
      )}
      <p className="muted">Vraag iets over je servers, of kies:</p>
      {EXAMPLES.map((example) => (
        <button key={example} type="button" className="small outline-accent" onClick={() => onExample(example)}>{example}</button>
      ))}
    </div>
  )
}

export function MessageList({ messages, status, onExample, placed = [], cards, cardsKey, shortcuts }: Props) {
  const follow = useFollowBottom(`${messages.at(-1)?.content}${messages.at(-1)?.check}${status}${cardsKey}`, messages.length)
  const cardsAt = (after: number) => placed.filter((one) => Math.min(one.after, messages.length) === after).map((one) => one.card)
  return (
    <div className="assistant__messages" aria-live="polite" ref={follow.ref} onScroll={follow.onScroll}>
      {messages.length === 0 && <Examples onExample={onExample} shortcuts={shortcuts} />}
      {cardsAt(0)}
      {messages.map((message, index) => (
        <Fragment key={index}>
          <div className={`assistant__message assistant__message--${message.role}`}>
            {message.role === 'user' ? message.content : <AnswerText text={message.content} />}
            {/* Outside the text of the model, so that it cannot be imitated by it. */}
            {message.check && <p className="assistant__check">{message.check}</p>}
          </div>
          {cardsAt(index + 1)}
        </Fragment>
      ))}
      {status && <p className="assistant__status">{status}</p>}
      {cards}
    </div>
  )
}
