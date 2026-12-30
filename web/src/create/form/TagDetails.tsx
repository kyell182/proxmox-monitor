// The tags that carry a value: until when and whose it is.

const UNTIL = 'until-'
const OWNER = 'owner-'
const MAX_OWNER = 24

interface Props {
  /** The tags that were not typed by hand. */
  tags: string[]
  /** Puts `value` behind the prefix, or takes that tag away when empty. */
  onSet: (prefix: string, value: string) => void
}

/** The tags with a value of their own, so that nobody has to know how they are spelled. */
export function TagDetails({ tags, onSet }: Props) {
  const valueOf = (prefix: string) => tags.find((tag) => tag.startsWith(prefix))?.slice(prefix.length) ?? ''
  return (
    <div className="create__grid">
      <label>
        Mag weg na
        <input type="date" value={valueOf(UNTIL)} onChange={(event) => onSet(UNTIL, event.target.value)} />
      </label>
      <label>
        Van wie
        <input value={valueOf(OWNER)} placeholder="bv. jan" maxLength={MAX_OWNER} autoComplete="off"
          onChange={(event) => onSet(OWNER, event.target.value.toLowerCase().replace(/\s+/g, '-'))} />
      </label>
    </div>
  )
}
