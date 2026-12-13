import { breakUp } from './breakUp'

/** The little markup the model is asked to use, turned into blocks. Anything else stays plain text. */
export type Level = 'error' | 'warning' | 'ok' | 'advice'

export interface Line {
  level: Level | null
  text: string
}

export type Block =
  | { kind: 'title'; text: string }
  | { kind: 'paragraph'; line: Line }
  | { kind: 'list'; lines: Line[] }

export interface Piece {
  style: 'plain' | 'strong' | 'emphasis' | 'code'
  text: string
}

const LEVELS: Record<string, Level> = { fout: 'error', 'let op': 'warning', goed: 'ok', advies: 'advice' }
const TITLE = /^#{1,4}\s+(.*)$/
const LIST_ITEM = /^(?:[-*•]|\d+[.)])\s+(.*)$/
// The mark may be wrapped in bold, which models like to do. `Advies:` is written without brackets.
const MARK = /^(?:\*\*)?(?:\[(fout|let op|goed)\](?:\*\*)?\s*:?|(advies)(?:\*\*)?:(?:\*\*)?)\s*/i
const INLINE = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)/

function toLine(text: string): Line {
  const mark = MARK.exec(text)
  return mark ? { level: LEVELS[(mark[1] ?? mark[2]).toLowerCase()], text: text.slice(mark[0].length) } : { level: null, text }
}

function addListItem(blocks: Block[], line: Line): void {
  const last = blocks.at(-1)
  if (last?.kind === 'list') last.lines.push(line)
  else blocks.push({ kind: 'list', lines: [line] })
}

export function parseAnswer(answer: string): Block[] {
  const blocks: Block[] = []
  for (const raw of answer.split('\n').flatMap(breakUp)) {
    const text = raw.trim()
    if (!text) continue
    const title = TITLE.exec(text)
    const item = LIST_ITEM.exec(text)
    if (title) blocks.push({ kind: 'title', text: title[1] })
    else if (item) addListItem(blocks, toLine(item[1]))
    else blocks.push({ kind: 'paragraph', line: toLine(text) })
  }
  return blocks
}

export function parseInline(text: string): Piece[] {
  return text.split(INLINE).filter(Boolean).map((part): Piece => {
    if (part.startsWith('**') && part.endsWith('**')) return { style: 'strong', text: part.slice(2, -2) }
    if (part.startsWith('`') && part.endsWith('`')) return { style: 'code', text: part.slice(1, -1) }
    if (part.length > 2 && part.startsWith('*') && part.endsWith('*')) return { style: 'emphasis', text: part.slice(1, -1) }
    return { style: 'plain', text: part }
  })
}
