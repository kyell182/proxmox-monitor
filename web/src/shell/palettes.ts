/** The colour sets to choose from; all but the first are in styles/palettes.css and glass.css. */
export const PALETTES = [
  { key: 'default', label: 'Standaard' },
  { key: 'graphite', label: 'Grafiet' },
  { key: 'forest', label: 'Woud' },
  { key: 'violet', label: 'Paars' },
  { key: 'sand', label: 'Zand' },
  { key: 'contrast', label: 'Hoog contrast' },
  { key: 'glass-aurora', label: 'Glas · aurora' },
  { key: 'glass-sunset', label: 'Glas · zonsondergang' },
] as const

export type Palette = (typeof PALETTES)[number]['key']

export const isPalette = (value: string | null): value is Palette => PALETTES.some((palette) => palette.key === value)
