// The tags of a machine as coloured labels.

import { tagColor, tagLabel } from './readTags'
import { tagStyle } from './tagStyle'

export function TagChips({ tags }: { tags: string[] }) {
  return tags.map((tag) => <span key={tag} className="chip tag-badge tag-chip" style={tagStyle(tagColor(tag))}>{tagLabel(tag).text}</span>)
}
