import { tagLabel } from './readTags'

const CLASSES = { plain: 'chip', accent: 'chip chip--accent', warn: 'chip chip--warn' }

export function TagChips({ tags }: { tags: string[] }) {
  return tags.map(tagLabel).map((label) => <span key={label.tag} className={`${CLASSES[label.tone]} tag-chip`}>{label.text}</span>)
}
