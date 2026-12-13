import { useRef, useState, type PointerEvent } from 'react'
import { pinchView, type Fingers } from './pinch'
import { fractionOf, type Selection } from './useDrag'

/** A change in width smaller than this is a resting hand, not a pinch. */
const SMALLEST_CHANGE = 0.05

interface Finger {
  start: number
  now: number
}

interface PinchActions {
  zoomIn?: (from: number, to: number) => void
  zoomOut: () => void
}

/** Two fingers on a chart: apart zooms in, together zooms out. One finger keeps scrolling the page. */
export function usePinch({ zoomIn, zoomOut }: PinchActions) {
  const fingers = useRef(new Map<number, Finger>())
  const [view, setView] = useState<Selection | null>(null)
  const width = view ? view.to - view.from : 1

  function reset() {
    fingers.current.clear()
    setView(null)
  }

  return {
    /** What will fill the chart after letting go, while zooming in. */
    preview: view && width < 1 ? { from: Math.max(0, view.from), to: Math.min(1, view.to) } : null,
    start(event: PointerEvent<HTMLElement>) {
      if (!zoomIn || event.pointerType !== 'touch') return
      for (const finger of fingers.current.values()) finger.start = finger.now
      fingers.current.set(event.pointerId, { start: fractionOf(event), now: fractionOf(event) })
    },
    move(event: PointerEvent<HTMLElement>) {
      const finger = fingers.current.get(event.pointerId)
      if (!finger) return
      finger.now = fractionOf(event)
      if (fingers.current.size !== 2) return
      const [first, second] = [...fingers.current.values()]
      setView(pinchView([first.start, second.start] as Fingers, [first.now, second.now] as Fingers))
    },
    finish() {
      if (view && width <= 1 - SMALLEST_CHANGE) zoomIn?.(Math.max(0, view.from), Math.min(1, view.to))
      if (view && width >= 1 + SMALLEST_CHANGE) zoomOut()
      reset()
    },
    /** The browser took the fingers over to scroll. */
    cancel: reset,
  }
}
