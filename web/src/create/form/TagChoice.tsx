// One tag in the form.

import { Tip } from '../../shared/Tip'
import { tagColor } from '../../tags/readTags'
import { tagStyle } from '../../tags/tagStyle'

interface Props {
  tag: string
  does: string
  isOn: boolean
  onToggle: () => void
}

/** One tag to switch on or off, in its own colour. */
export function TagChoice({ tag, does, isOn, onToggle }: Props) {
  return (
    <Tip text={does} isFocusable={false}>
      <button type="button" className="create__tag" style={tagStyle(tagColor(tag))} aria-pressed={isOn} onClick={onToggle}>{tag}</button>
    </Tip>
  )
}
