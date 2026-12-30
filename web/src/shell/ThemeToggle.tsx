// Light or dark, and the colour theme.

import { isPalette, PALETTES } from './palettes'
import './shell.css'
import { useTheme } from './useTheme'

export function ThemeToggle() {
  const { theme, toggle, palette, choosePalette } = useTheme()
  return (
    <span className="theme-choice">
      <select aria-label="Kleurthema" value={palette} onChange={(event) => isPalette(event.target.value) && choosePalette(event.target.value)}>
        {PALETTES.map(({ key, label }) => <option key={key} value={key}>{label}</option>)}
      </select>
      <button className="small" onClick={toggle} aria-label={theme === 'dark' ? 'Schakel naar licht' : 'Schakel naar donker'}>
        {theme === 'dark' ? 'Licht' : 'Donker'}
      </button>
    </span>
  )
}
