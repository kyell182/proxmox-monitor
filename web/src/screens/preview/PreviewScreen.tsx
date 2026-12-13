import { useCallback, useEffect, useState } from 'react'
import { ScreenStage } from '../ScreenStage'
import type { PreviewReply, ShowMessage } from './messages'
import { usePreviewSites } from './usePreviewSites'

const reply = (message: PreviewReply) => window.parent.postMessage(message, window.location.origin)

/** Listens to the settings page around it for what to show. */
function useShown() {
  const [shown, setShown] = useState<ShowMessage | null>(null)
  useEffect(() => {
    const listen = (event: MessageEvent<ShowMessage>) => {
      if (event.origin === window.location.origin && event.data?.type === 'screen-preview:show') setShown(event.data)
    }
    window.addEventListener('message', listen)
    reply({ type: 'screen-preview:ready' })
    return () => window.removeEventListener('message', listen)
  }, [])
  return shown
}

/** A screen that is not saved yet, drawn at the size of a tv. */
export function PreviewScreen() {
  const shown = useShown()
  const { sites, error } = usePreviewSites()
  const onPages = useCallback((count: number) => reply({ type: 'screen-preview:pages', count }), [])
  const data = shown && sites && {
    screen: { id: 'preview', ...shown.screen },
    sites: sites.filter((site) => shown.screen.siteIds.length === 0 || shown.screen.siteIds.includes(site.id)),
  }
  return <ScreenStage data={data} error={error} turning={{ page: shown?.page ?? 0, onPages }} />
}
