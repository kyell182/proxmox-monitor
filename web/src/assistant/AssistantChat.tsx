import { useState, type FormEvent } from 'react'
import './assistant.css'
import { LocationSelect } from './LocationSelect'
import { MessageList } from './MessageList'
import type { AssistantState } from './useAssistant'
import type { LocationChoice } from './useLocationChoice'

export function AssistantChat({ models, locations, choice, conversation, where }: AssistantState & { where: LocationChoice }) {
  const [question, setQuestion] = useState('')
  const { messages, isBusy, status, ask } = conversation

  function send(text: string) {
    if (!text.trim() || isBusy) return
    ask({ model: choice.model, location: where.location }, text.trim())
    setQuestion('')
  }

  function submit(event: FormEvent) {
    event.preventDefault()
    send(question)
  }

  return (
    <>
      <div className="assistant__choices">
        <LocationSelect locations={locations} {...where} />
        <select className="assistant__model" aria-label="Model" value={choice.model} disabled={models.length < 2}
          onChange={(event) => choice.choose(event.target.value)}>
          {models.map((name) => <option key={name}>{name}</option>)}
        </select>
      </div>
      <MessageList messages={messages} status={status} onExample={send} />
      <form className="assistant__form" onSubmit={submit}>
        <input aria-label="Vraag" placeholder="Stel een vraag…" value={question} maxLength={4000} onChange={(event) => setQuestion(event.target.value)} autoFocus />
        <button className="primary" disabled={isBusy}>Vraag</button>
      </form>
    </>
  )
}
