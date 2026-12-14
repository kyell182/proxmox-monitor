import { useEffect, useRef, useState } from 'react'

/** How high an element is, so that what is inside can take as much as fits. */
export function useRoom(assumed = 600) {
  const ref = useRef<HTMLDivElement>(null)
  const [height, setHeight] = useState(assumed)
  useEffect(() => {
    if (!ref.current || typeof ResizeObserver === 'undefined') return
    const watch = new ResizeObserver(([entry]) => setHeight(entry.contentRect.height))
    watch.observe(ref.current)
    return () => watch.disconnect()
  }, [])
  return { ref, height }
}
