import { useReactFlow } from '@xyflow/react'
import { useEffect, useRef } from 'react'
import { FIT_OPTIONS } from './fitOptions'

// The map library measures its new size itself first; fitting at once would use the old one.
const SETTLE_MILLISECONDS = 120

/** Shows the whole map again when its space changes, such as going to or leaving full screen. */
export function FitOnResize() {
  const probe = useRef<HTMLDivElement>(null)
  const { fitView } = useReactFlow()
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>
    const observer = new ResizeObserver(() => {
      clearTimeout(timer)
      timer = setTimeout(() => void fitView(FIT_OPTIONS), SETTLE_MILLISECONDS)
    })
    if (probe.current) observer.observe(probe.current)
    return () => {
      observer.disconnect()
      clearTimeout(timer)
    }
  }, [fitView])
  return <div ref={probe} className="map-probe" aria-hidden="true" />
}
