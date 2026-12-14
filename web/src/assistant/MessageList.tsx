import { AnswerText } from './answer/AnswerText'
import './answer/answer.css'
import type { Message } from './assistantApi'
import { useFollowBottom } from './useFollowBottom'

const EXAMPLES = ['Is er iets mis?', 'Welke machines staan uit?', 'Hoe gaat het met de schijven?']

interface Props {
  messages: Message[]
  status: string
  onExample: (question: string) => void
}

function Examples({ onExample }: { onExample: (question: string) => void }) {
  return (
    <div className="assistant__examples">
      <p className="muted">Vraag iets over je servers, of kies:</p>
      {EXAMPLES.map((example) => (
        <button key={example} type="button" className="small outline-accent" onClick={() => onExample(example)}>{example}</button>
      ))}
    </div>
  )
}

export function MessageList({ messages, status, onExample }: Props) {
  const follow = useFollowBottom(`${messages.at(-1)?.content}${messages.at(-1)?.check}${status}`, messages.length)
  return (
    <div className="assistant__messages" aria-live="polite" ref={follow.ref} onScroll={follow.onScroll}>
      {messages.length === 0 && <Examples onExample={onExample} />}
      {messages.map((message, index) => (
        <div key={index} className={`assistant__message assistant__message--${message.role}`}>
          {message.role === 'user' ? message.content : <AnswerText text={message.content} />}
          {/* Outside the text of the model, so that it cannot be imitated by it. */}
          {message.check && <p className="assistant__check">{message.check}</p>}
        </div>
      ))}
      {status && <p className="assistant__status">{status}</p>}
    </div>
  )
}
