import { useLayoutEffect, useRef, type ReactNode } from 'react'
import type { Size } from './canvas'
import { designScale, largestFit } from './fitScale'

interface FitProps {
  /** For content that stretches to any room, such as a chart: the size it looks right at. */
  design?: Size
  /** A chosen text size; 0 follows the room. */
  chosen: number
  children: ReactNode
}

function place(content: HTMLDivElement, room: Size, scale: number, isFilled: boolean) {
  content.style.width = `${room.width / scale}px`
  content.style.height = isFilled ? `${room.height / scale}px` : 'auto'
  content.style.transform = `scale(${scale})`
}

function scaleFor(content: HTMLDivElement, room: Size, design: Size | undefined, chosen: number): number {
  if (design) return chosen || designScale(room, design)
  const fits = (scale: number) => {
    place(content, room, scale, false)
    return content.scrollHeight <= room.height / scale + 1 && content.scrollWidth <= room.width / scale + 1
  }
  return largestFit(fits, chosen || undefined)
}

/** Makes what is inside as large or small as its frame, so that nothing overlaps or is cut off. */
export function Fit({ design, chosen, children }: FitProps) {
  const frame = useRef<HTMLDivElement>(null)
  const content = useRef<HTMLDivElement>(null)

  useLayoutEffect(() => {
    const [outer, inner] = [frame.current, content.current]
    if (!outer || !inner || typeof ResizeObserver === 'undefined') return
    const fit = () => {
      const room = { width: outer.clientWidth, height: outer.clientHeight }
      if (room.width && room.height) place(inner, room, scaleFor(inner, room, design, chosen), true)
    }
    const sizes = new ResizeObserver(fit)
    const changes = new MutationObserver(fit)
    sizes.observe(outer)
    // Only what is shown: the styles set here would otherwise call this again and again.
    changes.observe(inner, { childList: true, characterData: true, subtree: true })
    fit()
    return () => {
      sizes.disconnect()
      changes.disconnect()
    }
  }, [design, chosen])

  return (
    <div ref={frame} className="screen-fit">
      <div ref={content} className="screen-fit__content">{children}</div>
    </div>
  )
}
