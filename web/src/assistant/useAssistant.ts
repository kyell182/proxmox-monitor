import { useEffect, useState } from 'react'
import { fetchAssistant, type AssistantInfo } from './assistantApi'
import { useConversation } from './useConversation'
import { useModelChoice } from './useModelChoice'

/** Null without an AI model. Kept by the window, so that closing it does not lose what was said. */
export function useAssistant() {
  const [info, setInfo] = useState<AssistantInfo | null>(null)
  const conversation = useConversation()
  const choice = useModelChoice(info)

  useEffect(() => {
    fetchAssistant().then(setInfo).catch(() => setInfo(null))
  }, [])

  return info ? { models: info.models, locations: info.locations ?? [], choice, conversation } : null
}

export type AssistantState = NonNullable<ReturnType<typeof useAssistant>>
