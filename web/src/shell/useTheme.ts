import { useEffect, useSyncExternalStore } from 'react'
import { isPalette, type Palette } from './palettes'
import { createPreference } from './preference'

export type Theme = 'light' | 'dark'

const isTheme = (value: string | null): value is Theme => value === 'light' || value === 'dark'

function systemTheme(): Theme {
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

const themeChoice = createPreference('theme', isTheme, systemTheme)
const paletteChoice = createPreference<Palette>('palette', isPalette, () => 'default')

const toggleTheme = () => themeChoice.set(themeChoice.get() === 'dark' ? 'light' : 'dark')

/** The chosen theme, or the system's when nothing was chosen. The choice is remembered. */
export function useTheme() {
  const theme = useSyncExternalStore(themeChoice.subscribe, themeChoice.get)
  const palette = useSyncExternalStore(paletteChoice.subscribe, paletteChoice.get)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    document.documentElement.dataset.palette = palette
  }, [theme, palette])

  return { theme, toggle: toggleTheme, palette, choosePalette: paletteChoice.set }
}
