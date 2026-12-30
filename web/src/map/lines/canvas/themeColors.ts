// Makes the colours of the theme usable on a canvas.

const VARIABLE = /^var\((--[\w-]+)\)$/
/** A theme can change while the map is open; asking the page for every dot would be slow. */
const REMEMBER_MS = 1000

/** Reads the colours of the theme where the drawing surface stands. */
export function themeColors(element: Element): (wanted: string) => string {
  const known = new Map<string, string>()
  let since = 0
  return (wanted) => {
    const name = VARIABLE.exec(wanted)?.[1]
    if (!name) return wanted
    if (performance.now() - since > REMEMBER_MS) {
      known.clear()
      since = performance.now()
    }
    if (!known.has(name)) known.set(name, getComputedStyle(element).getPropertyValue(name).trim())
    return known.get(name)!
  }
}
