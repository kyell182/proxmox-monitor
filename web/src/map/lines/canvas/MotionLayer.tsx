import { useReactFlow } from '@xyflow/react'
import { useContext, useEffect, useRef } from 'react'
import { LineStyleContext } from '../style/LineStyleContext'
import { paint } from './draw/paint'
import { Motions } from './MotionContext'
import { prefersStill } from './prefersStill'
import { themeColors } from './themeColors'
import './motion-layer.css'

// Sharper than this costs a tv more than anybody sees.
const MOST_PIXEL_RATIO = 2

/** Makes the surface as large as the map and empties it. */
function clear(canvas: HTMLCanvasElement, context: CanvasRenderingContext2D, ratio: number): void {
  const [width, height] = [Math.round(canvas.clientWidth * ratio), Math.round(canvas.clientHeight * ratio)]
  if (canvas.width !== width || canvas.height !== height) Object.assign(canvas, { width, height })
  context.setTransform(1, 0, 0, 1, 0, 0)
  context.clearRect(0, 0, width, height)
}

/**
 * Everything that moves on the lines, on one surface under the boxes. An element per dot would make
 * the browser work out the whole map again for every picture, which a tv stick cannot keep up with.
 */
export function MotionLayer() {
  const ref = useRef<HTMLCanvasElement>(null)
  const { getViewport } = useReactFlow()
  const board = useContext(Motions)
  const { style } = useContext(LineStyleContext)

  useEffect(() => {
    const canvas = ref.current
    if (!canvas || typeof CanvasRenderingContext2D === 'undefined' || prefersStill()) return
    const context = canvas.getContext('2d')!
    const brush = { context, color: themeColors(canvas) }
    let next = 0
    const frame = (now: number) => {
      const ratio = Math.min(MOST_PIXEL_RATIO, window.devicePixelRatio || 1)
      const { x, y, zoom } = getViewport()
      clear(canvas, context, ratio)
      context.setTransform(zoom * ratio, 0, 0, zoom * ratio, x * ratio, y * ratio)
      const seconds = now / 1000
      for (const track of board.moved(seconds)) paint(brush, track, style)
      next = requestAnimationFrame(frame)
    }
    next = requestAnimationFrame(frame)
    return () => cancelAnimationFrame(next)
  }, [getViewport, board, style])

  return <canvas ref={ref} className="map-motion-layer" aria-hidden="true" />
}
