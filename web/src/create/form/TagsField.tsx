import { useState } from 'react'
import { KNOWN_TAGS } from '../../tags/catalogue'
import type { Kind } from '../createApi'
import { splitPackages } from '../order'
import { TagChoice } from './TagChoice'

/** The ones that make sense to give a machine right away. */
const GROUPS = [
  { title: 'Bewaking en back-up', tags: ['always-on', 'important', 'backup-daily'] },
  { title: 'Wat de monitor en de AI mogen', tags: ['ai-no-delete', 'ai-protected', 'ai-no-vlan', 'ai-scripts', 'ai-template'] },
]
const CHOICES = GROUPS.flatMap((group) => group.tags)
const does = (tag: string) => KNOWN_TAGS.find((one) => one.tag === tag)?.does ?? ''

interface Props {
  kind: Kind
  tags: string[]
  onChange: (tags: string[]) => void
}

export function TagsField({ kind, tags, onChange }: Props) {
  // Scripts only go into an existing container.
  const offered = (tag: string) => tag !== 'ai-scripts' || kind === 'container' || kind === 'clone'
  const chosen = tags.filter((tag) => CHOICES.includes(tag))
  // As typed; the order keeps the tags that are in it.
  const [text, setText] = useState(tags.filter((tag) => !CHOICES.includes(tag)).join(' '))
  const toggle = (tag: string) => onChange(tags.includes(tag) ? tags.filter((one) => one !== tag) : [...tags, tag])

  function type(next: string) {
    setText(next)
    onChange([...chosen, ...splitPackages(next)])
  }

  return (
    <details className="create__save">
      <summary>{tags.length ? `Tags (${tags.length}): ${tags.join(', ')}` : 'Tags'}</summary>
      <div className="create__tags">
        {GROUPS.map((group) => (
          <div key={group.title} role="group" aria-label={group.title}>
            <p className="muted">{group.title}</p>
            <div className="create__chips">
              {group.tags.filter(offered).map((tag) => <TagChoice key={tag} tag={tag} does={does(tag)} isOn={tags.includes(tag)} onToggle={() => toggle(tag)} />)}
            </div>
          </div>
        ))}
        <label>
          Eigen tags
          <input value={text} placeholder="bv. klas-3a owner-jan" autoComplete="off" onChange={(event) => type(event.target.value)} />
        </label>
        {/* Pointing does not exist on a phone, so what is chosen is also explained here. */}
        {chosen.map((tag) => <p key={tag} className="muted"><code>{tag}</code>: {does(tag)}</p>)}
      </div>
    </details>
  )
}
