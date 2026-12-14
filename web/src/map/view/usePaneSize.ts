import { useViewportStore } from '@xyflow/react'

/** How large the map is drawn; only usable inside its provider. */
export function usePaneSize() {
  const width = useViewportStore((state) => state.width)
  const height = useViewportStore((state) => state.height)
  return { width, height }
}
