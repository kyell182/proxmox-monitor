// The messages so far, and asking the next question.

import { useRef, useState } from 'react'
import { askAssistant, type AskOptions, type AssistantEvent, type Message } from './assistantApi'
import { toolLabel } from './toolLabels'

export function useConversation() {
  const [messages, setMessages] = useState<Message[]>([])
  const [isBusy, setIsBusy] = useState(false)
  const [status, setStatus] = useState('')
  const running = useRef<AbortController | null>(null)

  async function ask(options: AskOptions, question: string) {
    const asked: Message[] = [...messages, { role: 'user', content: question }]
    let answer = ''
    let check: string | undefined
    // Words can arrive faster than the screen is drawn: they are shown once per frame.
    let frame = 0
    const paint = () => {
      cancelAnimationFrame(frame)
      frame = 0
      setMessages([...asked, { role: 'assistant', content: answer, check }])
    }
    const show = (event: AssistantEvent) => {
      if (event.type === 'tool') return setStatus(toolLabel(event.name))
      if (event.type === 'reset') {
        answer = ''
        cancelAnimationFrame(frame)
        frame = 0
        setMessages(asked)
        return setStatus('Controleert zichzelf…')
      }
      if (event.type === 'check') check = event.text
      else answer += event.type === 'text' ? event.text : event.message
      setStatus('')
      if (event.type !== 'text') paint()
      else if (!frame) frame = requestAnimationFrame(paint)
    }
    setMessages(asked)
    setIsBusy(true)
    setStatus('Denkt na…')
    const controller = new AbortController()
    running.current = controller
    try {
      await askAssistant(options, asked, show, controller.signal)
      // A connection that drops can end without a word, for example when the monitor restarts.
      if (!answer) show({ type: 'error', message: 'Geen antwoord gekregen. Stel de vraag opnieuw.' })
    } catch (error) {
      const failure = error instanceof Error ? error.message : 'Onbekende fout'
      const stopped = answer ? '\n\nGestopt.' : 'Gestopt.'
      show({ type: 'error', message: controller.signal.aborted ? stopped : failure })
    }
    if (frame) paint()
    setStatus('')
    setIsBusy(false)
  }

  const stop = () => running.current?.abort()
  const reset = () => setMessages([])

  return { messages, isBusy, status, ask, stop, reset }
}
