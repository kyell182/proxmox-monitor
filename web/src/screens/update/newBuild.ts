// The built files have a new name whenever their content changes.
const BUILT_FILE = /\/assets\/[^"']+\.(?:js|css)/g

/** The files of the program this page is running. */
export function loadedFiles(page: Document = document): Set<string> {
  const tags = page.querySelectorAll('script[src], link[href]')
  return new Set([...tags].map((tag) => tag.getAttribute('src') ?? tag.getAttribute('href') ?? ''))
}

/**
 * Whether the server now gives out another program. A page without built files, such as an error
 * of a proxy or the development server, says nothing.
 */
export function isNewBuild(html: string, loaded: Set<string>): boolean {
  return (html.match(BUILT_FILE) ?? []).some((file) => !loaded.has(file))
}
