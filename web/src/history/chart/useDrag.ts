import { useState, type PointerEvent } from 'react'

/** A smaller movement is a click, not a selection. */
const SMALLEST_DRAG = 0.01

export interface Selection {
  from: number
  to: number
}

/** Where the pointer is across an element, from 0 at the left to 1 at the right. */
export function fractionOf(event: PointerEvent<HTMLElement>): number {
  const box = event.currentTarget.getBoundingClientRect()
  return Math.min(1, Math.max(0, (event.clientX - box.left) / box.width))
}

/** Dragging across a chart with the mouse; a finger keeps scrolling the page. */
export function useDrag(onSelect: ((from: number, to: number) => void) | undefined) {
  const [selection, setSelection] = useState<Selection | null>(null)

  return {
    selection,
    start(event: PointerEvent<HTMLElement>) {
      if (!onSelect || event.pointerType === 'touch' || event.button !== 0) return
      event.currentTarget.setPointerCapture?.(event.pointerId)
      setSelection({ from: fractionOf(event), to: fractionOf(event) })
    },
    move(event: PointerEvent<HTMLElement>) {
      const to = fractionOf(event)
      setSelection((current) => current && { ...current, to })
    },
    finish() {
      if (selection && Math.abs(selection.to - selection.from) >= SMALLEST_DRAG) {
        onSelect?.(Math.min(selection.from, selection.to), Math.max(selection.from, selection.to))
      }
      setSelection(null)
    },
  }
}
