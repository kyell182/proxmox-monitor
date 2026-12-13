/** Small models like to write a list, or a whole story, on one line. This puts the breaks back. */
// A dash that starts an item: after the end of a sentence and before a capital, so `1 - 2` stays.
const INLINE_ITEM = /(?<=[.:!?)])\s+[-•]\s+(?=[A-Z*[])/
const SENTENCE_END = /(?<=[.!?])\s+(?=[A-Z*[])/
const MARKUP = /^\s*(?:#|[-*•]\s|\d+[.)]\s|(?:\*\*)?(?:\[|Advies))/
// A verdict or an advice halfway a line gets a line of its own.
const VERDICT = /(?<=[.!?:])\s+(?=(?:\*\*)?(?:\[(?:fout|let op|goed)\]|Advies(?:\*\*)?:))/i
const LONG_LINE = 200
const SENTENCES_TOGETHER = 2

/** A long stretch in pieces of two sentences, with a closing question on its own. */
function paragraphs(text: string): string[] {
  if (text.length <= LONG_LINE) return [text]
  const sentences = text.split(SENTENCE_END)
  const question = sentences.length > 1 && sentences[sentences.length - 1].endsWith('?') ? sentences.pop() : undefined
  const pieces: string[] = []
  for (let start = 0; start < sentences.length; start += SENTENCES_TOGETHER) {
    pieces.push(sentences.slice(start, start + SENTENCES_TOGETHER).join(' '))
  }
  return question ? [...pieces, question] : pieces
}

export function breakUp(line: string): string[] {
  return line.split(VERDICT).flatMap(breakUpStretch)
}

function breakUpStretch(line: string): string[] {
  const [lead, ...items] = line.split(INLINE_ITEM)
  if (items.length === 0) return MARKUP.test(line) ? [line] : paragraphs(line)
  // What follows the first sentence of the last item is the rest of the story, not part of the list.
  const [last, ...after] = items[items.length - 1].split(SENTENCE_END)
  const list = [...items.slice(0, -1), last].map((item) => `- ${item}`)
  return [...breakUpStretch(lead), ...list, ...paragraphs(after.join(' '))]
}
