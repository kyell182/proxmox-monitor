import { useTheme } from './useTheme'

export function ThemeToggle() {
  const { theme, toggle } = useTheme()
  return (
    <button className="small" onClick={toggle} aria-label={theme === 'dark' ? 'Schakel naar licht' : 'Schakel naar donker'}>
      {theme === 'dark' ? 'Licht' : 'Donker'}
    </button>
  )
}
