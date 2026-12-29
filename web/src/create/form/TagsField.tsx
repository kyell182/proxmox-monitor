import { useState } from 'react'
import { KNOWN_TAGS } from '../../tags/catalogue'
import type { Kind } from '../createApi'
import { splitPackages } from '../order'

/** The ones that make sense to give a machine right away. */
const CHOICES = ['always-on', 'important', 'backup-daily', 'ai-no-delete', 'ai-protected', 'ai-no-vlan', 'ai-scripts', 'ai-template']

interface Props {
  kind: Kind
  tags: string[]
  onChange: (tags: string[]) => void
}

export function TagsField({ kind, tags, onChange }: Props) {
  // Scripts only go into an existing container.
  const choices = CHOICES.filter((tag) => tag !== 'ai-scripts' || kind === 'container' || kind === 'clone')
  const chosen = tags.filter((tag) => choices.includes(tag))
  // As typed; the order keeps the tags that are in it.
  const [text, setText] = useState(tags.filter((tag) => !choices.includes(tag)).join(' '))

  function type(next: string) {
    setText(next)
    onChange([...chosen, ...splitPackages(next)])
  }

  return (
    <details className="create__save">
      <summary>{tags.length ? `Tags: ${tags.join(', ')}` : 'Tags'}</summary>
      {choices.map((tag) => (
        <label key={tag} className="create__check">
          <input type="checkbox" checked={tags.includes(tag)} onChange={(event) => onChange(event.target.checked ? [...tags, tag] : tags.filter((one) => one !== tag))} />
          <span><code>{tag}</code> <span className="muted">{KNOWN_TAGS.find((one) => one.tag === tag)?.does}</span></span>
        </label>
      ))}
      <label>
        Eigen tags
        <input value={text} placeholder="bv. klas-3a owner-jan" autoComplete="off" onChange={(event) => type(event.target.value)} />
      </label>
    </details>
  )
}
