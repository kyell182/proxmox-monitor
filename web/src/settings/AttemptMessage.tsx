// Says whether saving or testing worked.

import type { Message } from './useAttempt'

export function AttemptMessage({ message }: { message: Message | null }) {
  if (!message) return null
  return <p className={message.isError ? 'alert' : 'settings__ok'} role="status">{message.text}</p>
}
