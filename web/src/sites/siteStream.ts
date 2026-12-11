import type { Site } from './site'

const STREAM_URL = '/api/stream'
const LOST_MESSAGE = 'De verbinding met de server is verbroken. Opnieuw proberen…'

export interface SiteStreamHandlers {
  onSites: (sites: Site[]) => void
  onError: (message: string) => void
}

/** Starts listening and returns the function that stops it. */
export type SiteStreamOpener = (handlers: SiteStreamHandlers) => () => void

/** The browser reconnects by itself after an error; the server then sends the current state at once. */
export const openSiteStream: SiteStreamOpener = ({ onSites, onError }) => {
  const source = new EventSource(STREAM_URL)
  source.onmessage = (event) => onSites(JSON.parse(event.data))
  source.onerror = () => onError(LOST_MESSAGE)
  return () => source.close()
}
