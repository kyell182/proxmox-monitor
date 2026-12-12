import { createContext, useContext, type ReactNode } from 'react'
import { fetchHistory, type HistoryLoader } from './history'

const HistoryContext = createContext<HistoryLoader>(fetchHistory)

export function HistoryProvider({ loader, children }: { loader: HistoryLoader; children: ReactNode }) {
  return <HistoryContext.Provider value={loader}>{children}</HistoryContext.Provider>
}

export function useHistoryLoader(): HistoryLoader {
  return useContext(HistoryContext)
}
