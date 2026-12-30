// Draws the little formatting a model may use in its answer.

import { memo } from 'react'
import { parseAnswer, parseInline, type Block, type Level, type Line } from './parseAnswer'

const LABELS: Record<Level, string> = { error: 'Fout', warning: 'Let op', ok: 'Goed', advice: 'Advies' }

// Built from elements, never from HTML: the text comes from a model.
function Inline({ text }: { text: string }) {
  return parseInline(text).map((piece, index) => {
    if (piece.style === 'strong') return <strong key={index}>{piece.text}</strong>
    if (piece.style === 'emphasis') return <em key={index}>{piece.text}</em>
    if (piece.style === 'code') return <code key={index}>{piece.text}</code>
    return piece.text
  })
}

function Marked({ line }: { line: Line }) {
  return (
    <>
      {line.level && <span className={`answer__label answer__label--${line.level}`}>{LABELS[line.level]}</span>}
      <Inline text={line.text} />
    </>
  )
}

const lineClass = (line: Line) => (line.level ? `answer__line answer__line--${line.level}` : 'answer__line')

function BlockView({ block }: { block: Block }) {
  if (block.kind === 'title') return <h3 className="answer__title"><Inline text={block.text} /></h3>
  if (block.kind === 'paragraph') return <p className={lineClass(block.line)}><Marked line={block.line} /></p>
  return (
    <ul className="answer__list">
      {block.lines.map((line, index) => <li key={index} className={lineClass(line)}><Marked line={line} /></li>)}
    </ul>
  )
}

// Kept while the text is the same: only the answer that is being written is read again.
export const AnswerText = memo(function AnswerText({ text }: { text: string }) {
  return (
    <div className="answer">
      {parseAnswer(text).map((block, index) => <BlockView key={index} block={block} />)}
    </div>
  )
})
