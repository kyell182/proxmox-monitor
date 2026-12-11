import { useEffect, useSyncExternalStore } from 'react'

export type Theme = 'light' | 'dark'

const STORAGE_KEY = 'theme'

function storedTheme(): Theme | null {
  try {
    const value = localStorage.getItem(STORAGE_KEY)
    return value === 'light' || value === 'dark' ? value : null
  } catch {
    // Storage can be unavailable (private mode, blocked data): then the system's choice applies.
    return null
  }
}

function systemTheme(): Theme {
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

// One theme for the whole window, shared by everything that shows or changes it.
let current: Theme = storedTheme() ?? systemTheme()
const listeners = new Set<() => void>()

function subscribe(listener: () => void): () => void {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

function toggleTheme(): void {
  current = current === 'dark' ? 'light' : 'dark'
  try {
    localStorage.setItem(STORAGE_KEY, current)
  } catch {
    // Not remembered, still applied.
  }
  listeners.forEach((listener) => listener())
}

/** The chosen theme, or the system's when nothing was chosen. The choice is remembered. */
export function useTheme(): { theme: Theme; toggle: () => void } {
  const theme = useSyncExternalStore(subscribe, () => current)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
  }, [theme])

  return { theme, toggle: toggleTheme }
}
