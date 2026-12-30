// The live connection with the server.

import type { Site } from './site'

const STREAM_URL = '/api/stream'
const RETRY_MILLISECONDS = 5000
const LOST_MESSAGE = 'De verbinding met de server is verbroken. Opnieuw proberen…'

export interface SiteStreamHandlers {
  onSites: (sites: Site[]) => void
  onError: (message: string) => void
}

/** Starts listening and returns the function that stops it. */
export type SiteStreamOpener = (handlers: SiteStreamHandlers) => () => void

/**
 * Keeps listening until stopped. After a lost connection the browser reconnects by itself, but after an error
 * answer, such as from a proxy while the server restarts, it gives up: then a new stream is opened here.
 * The server sends the current state at once.
 */
export const openSiteStream: SiteStreamOpener = ({ onSites, onError }) => {
  let source: EventSource
  let retry: ReturnType<typeof setTimeout> | undefined

  function connect() {
    source = new EventSource(STREAM_URL)
    source.onmessage = (event) => onSites(JSON.parse(event.data))
    source.onerror = () => {
      onError(LOST_MESSAGE)
      if (source.readyState === EventSource.CLOSED) retry = setTimeout(connect, RETRY_MILLISECONDS)
    }
  }

  connect()
  return () => {
    clearTimeout(retry)
    source.close()
  }
}
