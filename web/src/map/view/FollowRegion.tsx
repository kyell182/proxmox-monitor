import { useNodesInitialized, useReactFlow } from '@xyflow/react'
import { useEffect, useRef } from 'react'
import { toViewport, type MapRegion } from './region'
import { usePaneSize } from './usePaneSize'

/** Shows the remembered part once the map is measured, and again when the map gets another size. */
export function FollowRegion({ region }: { region: MapRegion }) {
  const { setViewport } = useReactFlow()
  const { width, height } = usePaneSize()
  const isMeasured = useNodesInitialized()
  const wanted = useRef(region)
  wanted.current = region

  useEffect(() => {
    if (isMeasured && width > 0) void setViewport(toViewport(wanted.current, { width, height }))
  }, [isMeasured, width, height, setViewport])

  return null
}
