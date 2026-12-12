import { useState, type FormEvent } from 'react'
import { MessageList } from './MessageList'
import type { useConversation } from './useConversation'
import type { useModelChoice } from './useModelChoice'

interface Props {
  models: string[]
  choice: ReturnType<typeof useModelChoice>
  conversation: ReturnType<typeof useConversation>
  onClose: () => void
}

export function AssistantPanel({ models, choice, conversation, onClose }: Props) {
  const [question, setQuestion] = useState('')
  const { messages, isBusy, status, ask } = conversation

  function send(text: string) {
    if (!text.trim() || isBusy) return
    ask(choice.model, text.trim())
    setQuestion('')
  }

  function submit(event: FormEvent) {
    event.preventDefault()
    send(question)
  }

  return (
    <aside className="assistant card" aria-label="Assistent">
      <header className="assistant__header">
        <h2>Assistent</h2>
        <select aria-label="Model" value={choice.model} disabled={models.length < 2} onChange={(event) => choice.choose(event.target.value)}>
          {models.map((name) => <option key={name}>{name}</option>)}
        </select>
        <button className="small quiet" onClick={onClose}>Sluiten</button>
      </header>
      <MessageList messages={messages} status={status} onExample={send} />
      <form className="assistant__form" onSubmit={submit}>
        <input aria-label="Vraag" placeholder="Stel een vraag…" value={question} maxLength={4000} onChange={(event) => setQuestion(event.target.value)} autoFocus />
        <button className="primary" disabled={isBusy}>Vraag</button>
      </form>
    </aside>
  )
}
