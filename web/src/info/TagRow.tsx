// One tag with what it does and which machines have it.

import type { Guest } from '../sites/site'
import { tagColor } from '../tags/readTags'
import { tagStyle } from '../tags/tagStyle'
import { TagMachines } from './TagMachines'

interface TagRowProps {
  tag: string
  does?: string
  guests: Guest[]
}

export function TagRow({ tag, does, guests }: TagRowProps) {
  const state = guests.length ? 'info-tags--used' : 'info-tags--unused'
  return (
    <li className={state}>
      <span className="info-tags__name">
        <code className="tag-badge" style={tagStyle(tagColor(tag))}>{tag}</code>
        {guests.length > 1 && <span className="info-tags__count">{guests.length}</span>}
      </span>
      <span>{does}</span>
      <TagMachines guests={guests} />
    </li>
  )
}
