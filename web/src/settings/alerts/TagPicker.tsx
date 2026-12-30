// Narrows a rule down to tags.

import { useState, type KeyboardEvent } from 'react'
import { splitList } from './alerts'

const OTHER = ':other'

interface TagPickerProps {
  chosen: string[]
  /** The tags that machines have now. */
  known: string[]
  onChange: (chosen: string[]) => void
}

/** A tag that no machine has yet, such as the one of a class that still has to be made. */
function OtherTag({ onAdd }: { onAdd: (tags: string[]) => void }) {
  const [text, setText] = useState('')
  const add = () => {
    onAdd(splitList(text.toLowerCase()))
    setText('')
  }
  const addOnEnter = (event: KeyboardEvent) => {
    if (event.key !== 'Enter') return
    // Enter would otherwise save the whole rule.
    event.preventDefault()
    add()
  }
  return (
    <span className="tag-picker__other">
      <input aria-label="Nieuwe tag" autoFocus value={text} placeholder="project-x" onChange={(event) => setText(event.target.value)} onKeyDown={addOnEnter} />
      <button type="button" className="small" disabled={!text.trim()} onClick={add}>Toevoegen</button>
    </span>
  )
}

export function TagPicker({ chosen, known, onChange }: TagPickerProps) {
  const [isTyping, setIsTyping] = useState(false)
  const add = (tags: string[]) => {
    onChange([...new Set([...chosen, ...tags])])
    setIsTyping(false)
  }
  const pick = (value: string) => (value === OTHER ? setIsTyping(true) : add([value]))
  return (
    <div className="tag-picker">
      <label>
        Alleen machines met tag
        <select value="" onChange={(event) => pick(event.target.value)}>
          <option value="" disabled>{chosen.length === 0 ? 'Alle machines – kies om te beperken' : 'Nog een tag erbij'}</option>
          {known.filter((tag) => !chosen.includes(tag)).map((tag) => <option key={tag} value={tag}>{tag}</option>)}
          <option value={OTHER}>Andere tag typen…</option>
        </select>
      </label>
      {isTyping && <OtherTag onAdd={add} />}
      {chosen.length > 0 && (
        <span className="tag-picker__chosen">
          {chosen.map((tag) => (
            <button key={tag} type="button" className="chip" aria-label={`Tag ${tag} weghalen`} onClick={() => onChange(chosen.filter((entry) => entry !== tag))}>
              {tag} ✕
            </button>
          ))}
        </span>
      )}
      {chosen.length > 0 && <span className="muted">Problemen van servers, schijven en pools vallen dan buiten deze regel.</span>}
    </div>
  )
}
