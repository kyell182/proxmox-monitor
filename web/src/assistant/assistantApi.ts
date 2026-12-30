// Talking to /api/assistant, including reading the streamed answer.

export interface Message {
  role: 'user' | 'assistant'
  content: string
  /** What the monitor itself says about an answer: what was really prepared. */
  check?: string
}

export type AssistantEvent =
  | { type: 'text'; text: string }
  | { type: 'tool'; name: string }
  | { type: 'check'; text: string }
  // The answer so far is withdrawn and written anew.
  | { type: 'reset' }
  | { type: 'error'; message: string }

// The server refuses more, and longer conversations only slow the model down.
const MAX_MESSAGES = 11
const MAX_MESSAGE_LENGTH = 4000

export interface AssistantLocation {
  id: string
  name: string
  /** Whether something can be proposed and carried out here. */
  canPropose: boolean
}

export interface AssistantInfo {
  // The model from the settings, used until another one is chosen.
  model: string
  models: string[]
  locations?: AssistantLocation[]
}

/** What one question is asked with; an empty location means all of them. */
export interface AskOptions {
  model: string
  location: string
}

/** Null when there is no assistant: the server has no AI model, or this user may not use it. */
export async function fetchAssistant(): Promise<AssistantInfo | null> {
  const response = await fetch('/api/assistant')
  if (!response.ok) return null
  const info = await response.json()
  return info.model ? info : null
}

export async function askAssistant({ model, location }: AskOptions, messages: Message[], onEvent: (event: AssistantEvent) => void, signal?: AbortSignal): Promise<void> {
  const response = await fetch('/api/assistant', {
    method: 'POST',
    signal,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ model, location: location || null, utcOffsetMinutes: -new Date().getTimezoneOffset(), messages: messages.slice(-MAX_MESSAGES).map(shorten) }),
  })
  if (!response.ok || !response.body) {
    const detail = (await response.json().catch(() => null))?.detail
    throw new Error(typeof detail === 'string' ? detail : `De server antwoordde met status ${response.status}`)
  }
  await readLines(response.body, (line) => onEvent(JSON.parse(line)))
}

// A long earlier answer must not make the next question fail.
const shorten = (message: Message): Message => ({ ...message, content: message.content.slice(0, MAX_MESSAGE_LENGTH) })

async function readLines(body: ReadableStream<Uint8Array>, onLine: (line: string) => void): Promise<void> {
  const reader = body.getReader()
  const decoder = new TextDecoder()
  let rest = ''
  for (let part = await reader.read(); !part.done; part = await reader.read()) {
    const lines = (rest + decoder.decode(part.value, { stream: true })).split('\n')
    rest = lines.pop() ?? ''
    lines.filter(Boolean).forEach(onLine)
  }
  if (rest) onLine(rest)
}
