// Hands the chosen line style to the lines.

import { createContext } from 'react'
import { DEFAULT_LINE_STYLE, type LineStyle } from './lineStyle'

interface Choice {
  style: LineStyle
  change: (wanted: Partial<LineStyle>) => void
}

/** The style of the lines of one map. */
export const LineStyleContext = createContext<Choice>({ style: DEFAULT_LINE_STYLE, change: () => undefined })

/** What a tv screen was set to; its maps do not follow what a person chose in the browser. */
export const ScreenLineStyle = createContext<LineStyle>(DEFAULT_LINE_STYLE)
