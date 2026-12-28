import { useState } from 'react'
import { proposeOrder, type Order } from './createApi'

export interface Sending {
  order: Order
  /** Empty while the server is still at it. */
  error: string
}

/**
 * A filled-in form on its way. Kept outside the form, so that the person can go on at once while the monitor and
 * the second AI look at it.
 */
export function useSending(onProposed: () => Promise<unknown>) {
  const [sending, setSending] = useState<Sending | null>(null)

  async function send(order: Order) {
    setSending({ order, error: '' })
    try {
      await proposeOrder(order)
      await onProposed()
      setSending(null)
    } catch (failure) {
      setSending({ order, error: failure instanceof Error ? failure.message : 'Onbekende fout' })
    }
  }

  return { sending, send, clear: () => setSending(null) }
}
