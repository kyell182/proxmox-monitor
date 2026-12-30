// Scales content so it fits its block.

import { useLayoutEffect, useRef, type ReactNode } from 'react'
import type { Size } from '../canvas'
import { designScale, isCutOffSideways, largestFit } from './fitScale'

export interface FitRule {
  /** For content that stretches to any room, such as a chart: the size it looks right at. */
  design?: Size
  /** A long list takes turns when it is too high, so only its width decides the size. */
  isPaged?: boolean
}

interface FitProps {
  rule: FitRule
  /** A chosen text size; 0 follows the room. */
  chosen: number
  children: ReactNode
}

function place(content: HTMLDivElement, room: Size, scale: number, isFilled: boolean) {
  content.style.width = `${room.width / scale}px`
  content.style.height = isFilled ? `${room.height / scale}px` : 'auto'
  content.style.transform = `scale(${scale})`
}

function scaleFor(content: HTMLDivElement, room: Size, { design, isPaged }: FitRule, chosen: number): number {
  const fits = (scale: number) => {
    // Content that stretches gets the whole height; the rest shows how high it is by itself.
    place(content, room, scale, Boolean(design))
    const isTooHigh = !isPaged && content.scrollHeight > room.height / scale + 1
    return !isTooHigh && content.scrollWidth <= room.width / scale + 1 && !isCutOffSideways(content)
  }
  return largestFit(fits, chosen || (design && designScale(room, design)))
}

/** Makes what is inside as large or small as its frame, so that nothing overlaps or is cut off. */
export function Fit({ rule, chosen, children }: FitProps) {
  const frame = useRef<HTMLDivElement>(null)
  const content = useRef<HTMLDivElement>(null)

  useLayoutEffect(() => {
    const [outer, inner] = [frame.current, content.current]
    if (!outer || !inner || typeof ResizeObserver === 'undefined') return
    const fit = () => {
      const room = { width: outer.clientWidth, height: outer.clientHeight }
      if (room.width && room.height) place(inner, room, scaleFor(inner, room, rule, chosen), true)
    }
    const sizes = new ResizeObserver(fit)
    const changes = new MutationObserver(fit)
    sizes.observe(outer)
    // Only what is shown: the styles set here would otherwise call this again and again.
    changes.observe(inner, { childList: true, characterData: true, subtree: true })
    // Text is measured again once its font is there.
    void document.fonts?.ready.then(fit)
    fit()
    return () => {
      sizes.disconnect()
      changes.disconnect()
    }
  }, [rule, chosen])

  return (
    <div ref={frame} className="screen-fit">
      <div ref={content} className="screen-fit__content">{children}</div>
    </div>
  )
}
