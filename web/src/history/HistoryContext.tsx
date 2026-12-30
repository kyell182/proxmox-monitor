// Where the graphs get their data: the API, or a screen with its own link.

import { createContext, useContext, type ReactNode } from 'react'
import { fetchHistory, fetchLines, type HistoryLoader, type LinesLoader } from './history'

const HistoryContext = createContext<HistoryLoader>(fetchHistory)
const LinesContext = createContext<LinesLoader>(fetchLines)

interface HistoryProviderProps {
  loader: HistoryLoader
  linesLoader?: LinesLoader
  children: ReactNode
}

export function HistoryProvider({ loader, linesLoader = fetchLines, children }: HistoryProviderProps) {
  return (
    <HistoryContext.Provider value={loader}>
      <LinesContext.Provider value={linesLoader}>{children}</LinesContext.Provider>
    </HistoryContext.Provider>
  )
}

export function useHistoryLoader(): HistoryLoader {
  return useContext(HistoryContext)
}

export function useLinesLoader(): LinesLoader {
  return useContext(LinesContext)
}
