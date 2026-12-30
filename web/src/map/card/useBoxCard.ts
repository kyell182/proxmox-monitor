// Opening, keeping and closing info cards.

import { useCallback, useEffect, useRef, useState } from 'react'

const SHOW_DELAY_MILLISECONDS = 200
// Long enough to move the mouse from the box onto its card without the card going away.
const HIDE_DELAY_MILLISECONDS = 300

/** Which box has its card open: the one under the mouse, or the one clicked to keep it there. */
export function useBoxCard() {
  const [hoveredId, setHoveredId] = useState<string | null>(null)
  const [pinnedId, setPinnedId] = useState<string | null>(null)
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined)

  const hoverLater = useCallback((id: string | null, delay: number) => {
    clearTimeout(timer.current)
    timer.current = setTimeout(() => setHoveredId(id), delay)
  }, [])
  const enter = useCallback((id: string) => hoverLater(id, SHOW_DELAY_MILLISECONDS), [hoverLater])
  const leave = useCallback(() => hoverLater(null, HIDE_DELAY_MILLISECONDS), [hoverLater])
  const stay = useCallback(() => clearTimeout(timer.current), [])
  const close = useCallback(() => {
    clearTimeout(timer.current)
    setHoveredId(null)
    setPinnedId(null)
  }, [])

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => event.key === 'Escape' && close()
    window.addEventListener('keydown', onKey)
    return () => {
      window.removeEventListener('keydown', onKey)
      clearTimeout(timer.current)
    }
  }, [close])

  return { openId: pinnedId ?? hoveredId, isPinned: pinnedId !== null, pin: setPinnedId, enter, leave, stay, close }
}

export type BoxCard = ReturnType<typeof useBoxCard>
