// Which model answers.

import { useState } from 'react'
import type { AssistantInfo } from './assistantApi'

const STORAGE_KEY = 'proxmox-monitor:assistant-model'

/** The chosen model is remembered in this browser, as long as the server still offers it. */
export function useModelChoice(info: AssistantInfo | null) {
  const [chosen, setChosen] = useState(() => localStorage.getItem(STORAGE_KEY))
  const model = chosen && info?.models.includes(chosen) ? chosen : (info?.model ?? '')

  function choose(name: string) {
    localStorage.setItem(STORAGE_KEY, name)
    setChosen(name)
  }

  return { model, choose }
}
