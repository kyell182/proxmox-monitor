import { useState } from 'react'
import { askAssistant, type AskOptions, type AssistantEvent, type Message } from './assistantApi'

export function useConversation() {
  const [messages, setMessages] = useState<Message[]>([])
  const [isBusy, setIsBusy] = useState(false)
  const [status, setStatus] = useState('')

  async function ask(options: AskOptions, question: string) {
    const asked: Message[] = [...messages, { role: 'user', content: question }]
    let answer = ''
    let check: string | undefined
    const show = (event: AssistantEvent) => {
      if (event.type === 'tool') return setStatus(`Kijkt bij ${event.name}…`)
      if (event.type === 'reset') {
        answer = ''
        setMessages(asked)
        return setStatus('Controleert zichzelf…')
      }
      if (event.type === 'check') check = event.text
      else answer += event.type === 'text' ? event.text : event.message
      setStatus('')
      setMessages([...asked, { role: 'assistant', content: answer, check }])
    }
    setMessages(asked)
    setIsBusy(true)
    setStatus('Denkt na…')
    try {
      await askAssistant(options, asked, show)
      // A connection that drops can end without a word, for example when the monitor restarts.
      if (!answer) show({ type: 'error', message: 'Geen antwoord gekregen. Stel de vraag opnieuw.' })
    } catch (error) {
      show({ type: 'error', message: error instanceof Error ? error.message : 'Onbekende fout' })
    }
    setStatus('')
    setIsBusy(false)
  }

  return { messages, isBusy, status, ask }
}
