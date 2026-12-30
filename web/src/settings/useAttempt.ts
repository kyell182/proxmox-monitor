// What a form tells after trying something.

import { useState } from 'react'

export interface Message {
  text: string
  isError: boolean
}

/** What a form tells about the last thing it tried. */
export function useAttempt() {
  const [message, setMessage] = useState<Message | null>(null)
  const clear = () => setMessage(null)
  const refuse = (text: string) => setMessage({ text, isError: true })

  async function attempt(action: () => Promise<unknown>, done: string, busy = '') {
    setMessage(busy ? { text: busy, isError: false } : null)
    try {
      await action()
      setMessage({ text: done, isError: false })
    } catch (failure) {
      refuse((failure as Error).message)
    }
  }

  return { message, clear, refuse, attempt }
}
