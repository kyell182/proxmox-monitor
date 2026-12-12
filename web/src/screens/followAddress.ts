import { screenTokenFrom } from './screen'

/**
 * Pasting another screen's link in the same tab only changes the part after the #,
 * which does not load the page again. Without this the first screen would stay.
 */
export function followAddress(shownToken: string | null, reload: () => void): () => void {
  const check = () => {
    if (screenTokenFrom(window.location.hash) !== shownToken) reload()
  }
  window.addEventListener('hashchange', check)
  return () => window.removeEventListener('hashchange', check)
}
