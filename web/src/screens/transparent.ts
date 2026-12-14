/**
 * A screen without a background of its own, so that it can lie over something else (for example LiveSaver,
 * which shows a screen over its own theme). Asked for with `?doorzichtig` (or `?transparent`) before the `#`.
 */
const TRANSPARENT_PARAMS = ['doorzichtig', 'transparent']

export function wantsTransparent(search: string): boolean {
  const params = new URLSearchParams(search)
  return TRANSPARENT_PARAMS.some((name) => params.has(name) && params.get(name) !== '0')
}

/** Marks the page, so that screen.css drops the background. */
export function applyTransparent(search = window.location.search): void {
  document.documentElement.toggleAttribute('data-transparent', wantsTransparent(search))
}
