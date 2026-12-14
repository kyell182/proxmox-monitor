import { useCallback, useEffect, useRef, useState } from 'react'
import type { PreviewReply, ShowMessage } from '../../../screens/preview/messages'
import type { ScreenSettings } from '../../../screens/screen'

export const TV_WIDTH = 1920

/** Keeps the preview window up to date with the form, and fitted to the room it gets. */
export function usePreviewWindow(screen: ScreenSettings, page: number) {
  const box = useRef<HTMLDivElement>(null)
  const frame = useRef<HTMLIFrameElement>(null)
  const [pages, setPages] = useState(0)
  const [scale, setScale] = useState(0.3)

  const show = useCallback(() => {
    const message: ShowMessage = { type: 'screen-preview:show', screen, page }
    frame.current?.contentWindow?.postMessage(message, window.location.origin)
  }, [screen, page])

  useEffect(() => {
    const listen = (event: MessageEvent<PreviewReply>) => {
      if (event.source !== frame.current?.contentWindow) return
      if (event.data.type === 'screen-preview:ready') show()
      if (event.data.type === 'screen-preview:pages') setPages(event.data.count)
    }
    window.addEventListener('message', listen)
    show()
    return () => window.removeEventListener('message', listen)
  }, [show])

  useEffect(() => {
    if (!box.current || typeof ResizeObserver === 'undefined') return
    const watch = new ResizeObserver(([entry]) => setScale(entry.contentRect.width / TV_WIDTH))
    watch.observe(box.current)
    return () => watch.disconnect()
  }, [])

  return { box, frame, pages, scale }
}
