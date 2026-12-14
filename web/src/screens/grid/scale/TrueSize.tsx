import { useContext, type ReactNode } from 'react'
import { CanvasScale } from './canvasScale'

/**
 * Takes the scaling of the canvas away again, so that what is inside is drawn in real pixels. The map
 * library measures where its lines begin on screen and does not know about a scale around it.
 */
export function TrueSize({ children }: { children: ReactNode }) {
  const scale = useContext(CanvasScale)
  const share = `${scale * 100}%`
  return (
    <div className="screen-true-size">
      <div className="screen-true-size__content" style={{ width: share, height: share, transform: `scale(${1 / scale})` }}>
        {children}
      </div>
    </div>
  )
}
