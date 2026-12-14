import { Controls, useReactFlow } from '@xyflow/react'
import { toRegion, type MapRegion } from './region'
import { usePaneSize } from './usePaneSize'

/** Long enough for the animation of a zoom button to end. */
const AFTER_ZOOM = 300

/** The zoom buttons, which remember like the mouse does. Fitting everything forgets. */
export function MapZoom({ onRegion }: { onRegion?: (region: MapRegion | null) => void }) {
  const { getViewport } = useReactFlow()
  const pane = usePaneSize()
  const remember = () => setTimeout(() => onRegion?.(toRegion(getViewport(), pane)), AFTER_ZOOM)
  return <Controls showInteractive={false} onZoomIn={remember} onZoomOut={remember} onFitView={() => onRegion?.(null)} />
}
