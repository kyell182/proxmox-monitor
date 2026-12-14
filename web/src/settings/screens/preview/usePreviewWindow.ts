import { useCallback, useEffect, useRef, useState } from 'react'
import { FULL_HD, canvasSize } from '../../../screens/grid/canvas'
import type { PreviewReply, ShowMessage } from '../../../screens/preview/messages'
import type { ScreenSettings } from '../../../screens/screen'

/** Keeps the preview window up to date with the form, and fitted to the room it gets. */
export function usePreviewWindow(screen: ScreenSettings, page: number) {
  // Only a layout arranged by hand is made for a certain screen; the rest follows any screen.
  const size = canvasSize(screen.pages?.length ? screen.canvas : FULL_HD)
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
    const watch = new ResizeObserver(([entry]) => setScale(entry.contentRect.width / size.width))
    watch.observe(box.current)
    return () => watch.disconnect()
  }, [size.width])

  return { box, frame, pages, scale, size }
}
