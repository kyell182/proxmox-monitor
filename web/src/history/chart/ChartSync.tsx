import { createContext, useContext, useState, type ReactNode } from 'react'
import type { ChartRange } from './chartGeometry'

/** What the charts of one card share: the moment being pointed at, and zooming. */
interface Sync {
  hoverTime: number | null
  setHoverTime: (time: number | null) => void
  /** Missing where zooming is not possible. */
  onZoom?: (range: ChartRange) => void
}

const SyncContext = createContext<Sync>({ hoverTime: null, setHoverTime: () => undefined })

export function ChartSync({ onZoom, children }: { onZoom?: Sync['onZoom']; children: ReactNode }) {
  const [hoverTime, setHoverTime] = useState<number | null>(null)
  return <SyncContext.Provider value={{ hoverTime, setHoverTime, onZoom }}>{children}</SyncContext.Provider>
}

export function useChartSync(): Sync {
  return useContext(SyncContext)
}
