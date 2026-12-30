// The field to type a question in.

import { useState, type FormEvent, type KeyboardEvent } from 'react'

interface Props {
  isBusy: boolean
  onSend: (question: string) => void
  onStop: () => void
}

/** Enter sends, Shift+Enter starts a new line. */
export function QuestionForm({ isBusy, onSend, onStop }: Props) {
  const [question, setQuestion] = useState('')

  function send() {
    if (!question.trim() || isBusy) return
    onSend(question.trim())
    setQuestion('')
  }

  function submit(event: FormEvent) {
    event.preventDefault()
    send()
  }

  function keyDown(event: KeyboardEvent) {
    if (event.key !== 'Enter' || event.shiftKey || event.nativeEvent.isComposing) return
    event.preventDefault()
    send()
  }

  return (
    <form className="assistant__form" onSubmit={submit}>
      <textarea aria-label="Vraag" placeholder="Stel een vraag… (Shift+Enter voor een nieuwe regel)" rows={1} maxLength={4000}
        value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={keyDown} autoFocus />
      {isBusy
        ? <button type="button" onClick={onStop}>Stop</button>
        : <button className="primary">Vraag</button>}
    </form>
  )
}
