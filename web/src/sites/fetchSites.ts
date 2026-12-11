import type { Site } from './site'

export async function fetchSites(): Promise<Site[]> {
  const response = await fetch('/api/sites')
  if (!response.ok) throw new Error(`De server antwoordde met status ${response.status}`)
  return response.json()
}
