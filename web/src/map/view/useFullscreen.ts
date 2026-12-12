import { useCallback, useEffect, useState, type RefObject } from 'react'

/**
 * Lets an element fill the whole screen. It asks the browser for real full screen and falls back
 * to covering the page, so it also works where that is refused. Escape leaves it in both cases.
 */
export function useFullscreen(element: RefObject<HTMLElement | null>) {
  const [isFullscreen, setIsFullscreen] = useState(false)

  useEffect(() => {
    const onChange = () => document.fullscreenElement === null && setIsFullscreen(false)
    const onKey = (event: KeyboardEvent) => event.key === 'Escape' && setIsFullscreen(false)
    document.addEventListener('fullscreenchange', onChange)
    window.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('fullscreenchange', onChange)
      window.removeEventListener('keydown', onKey)
    }
  }, [])

  const toggle = useCallback(() => {
    setIsFullscreen(!isFullscreen)
    // A refusal is fine: the element then still covers the page.
    if (!isFullscreen) void element.current?.requestFullscreen?.().catch(() => undefined)
    else if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined)
  }, [element, isFullscreen])

  return { isFullscreen, toggle }
}
