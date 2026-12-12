import { useEffect, useState } from 'react'
import { AssistantPanel } from './AssistantPanel'
import { fetchAssistant, type AssistantInfo } from './assistantApi'
import './assistant.css'
import { useConversation } from './useConversation'
import { useModelChoice } from './useModelChoice'

/** The button in the header and the window it opens. Shows nothing without an AI model. */
export function Assistant() {
  const [info, setInfo] = useState<AssistantInfo | null>(null)
  const [isOpen, setIsOpen] = useState(false)
  // Kept here, so that closing the window does not lose what was said.
  const conversation = useConversation()
  const choice = useModelChoice(info)

  useEffect(() => {
    fetchAssistant().then(setInfo).catch(() => setInfo(null))
  }, [])

  if (!info) return null
  return (
    <>
      <button className="small" aria-expanded={isOpen} onClick={() => setIsOpen(!isOpen)}>Assistent</button>
      {isOpen && <AssistantPanel models={info.models} choice={choice} conversation={conversation} onClose={() => setIsOpen(false)} />}
    </>
  )
}
