// Reloads an open screen when the server has a newer web page.

import { useEffect } from 'react'
import { isNewBuild, loadedFiles } from './newBuild'

export const CHECK_EVERY_MS = 60_000

async function serverPage(): Promise<string> {
  const response = await fetch('/', { cache: 'no-store' })
  return response.ok ? response.text() : ''
}

const reloadPage = () => window.location.reload()

/** A tv stays open for weeks and nobody presses reload there, so it takes up an update itself. */
export function useReloadOnNewVersion(reload = reloadPage): void {
  useEffect(() => {
    const check = () =>
      serverPage().then(
        (html) => isNewBuild(html, loadedFiles()) && reload(),
        // No answer is what a server does while it is being updated; the next check asks again.
        () => undefined,
      )
    const timer = window.setInterval(check, CHECK_EVERY_MS)
    return () => window.clearInterval(timer)
  }, [reload])
}
