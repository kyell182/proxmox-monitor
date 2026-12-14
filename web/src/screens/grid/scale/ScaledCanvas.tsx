import { useEffect, useState, type ReactNode } from 'react'
import type { Size } from '../canvas'
import { CanvasScale } from './canvasScale'

/** What can be seen; a browser that is zoomed in shows less than its window says. */
const windowSize = (): Size => ({
  width: window.visualViewport?.width ?? window.innerWidth,
  height: window.visualViewport?.height ?? window.innerHeight,
})

/**
 * Draws at the size the layout was made for and scales that as a whole, so it looks the same on every
 * screen, also on a tv browser that reports another size than the panel has.
 */
export function ScaledCanvas({ size, margin = 0, children }: { size: Size; margin?: number; children: ReactNode }) {
  const [room, setRoom] = useState(windowSize)
  useEffect(() => {
    const measure = () => setRoom(windowSize())
    const watched = [window, window.visualViewport]
    watched.forEach((target) => target?.addEventListener('resize', measure))
    return () => watched.forEach((target) => target?.removeEventListener('resize', measure))
  }, [])
  const scale = Math.min(room.width / size.width, room.height / size.height) * (1 - (2 * margin) / 100)
  const left = (room.width - size.width * scale) / 2
  const top = (room.height - size.height * scale) / 2
  return (
    <div className="screen-canvas" style={{ width: size.width, height: size.height, transform: `translate(${left}px, ${top}px) scale(${scale})` }}>
      <CanvasScale.Provider value={scale}>{children}</CanvasScale.Provider>
    </div>
  )
}
