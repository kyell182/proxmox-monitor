/** A call to the settings API. A refusal carries the server's Dutch reason, which is shown as it is. */
export async function request<Result>(url: string, method = 'GET', body?: unknown): Promise<Result> {
  const response = await fetch(url, {
    method,
    headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (!response.ok) throw new Error(await reasonOf(response))
  return response.status === 204 ? (undefined as Result) : response.json()
}

async function reasonOf(response: Response): Promise<string> {
  const detail = (await response.json().catch(() => null))?.detail
  if (typeof detail === 'string') return detail
  // A field the server refused: its message starts with a technical prefix.
  if (Array.isArray(detail) && detail[0]?.msg) return String(detail[0].msg).replace(/^Value error, /, '')
  return `De server antwoordde met status ${response.status}`
}
