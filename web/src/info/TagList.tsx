import type { Guest } from '../sites/site'
import { KNOWN_TAGS, TAG_GROUPS } from '../tags/catalogue'
import { guestsWith, otherTags } from '../tags/readTags'
import { TagRow } from './TagRow'

/** What every tag does, and which machines here have it. */
export function TagList({ guests }: { guests: Guest[] }) {
  const others = otherTags(guests)
  return (
    <section className="card">
      <h2>Tags</h2>
      <p className="muted">
        Tags zet je in Proxmox: klik de machine aan, dan het potloodje naast haar naam bovenaan. De monitor leest ze alleen.
      </p>
      {TAG_GROUPS.map(({ key, title }) => (
        <div key={key} className={`info-group info-group--${key}`}>
          <h3>{title}</h3>
          <ul className="info-tags">
            {KNOWN_TAGS.filter((known) => known.group === key).map((known) => (
              <TagRow key={known.tag} tag={known.tag} does={known.does} guests={guestsWith(guests, known)} />
            ))}
          </ul>
        </div>
      ))}
      {others.length > 0 && (
        <div className="info-group info-group--own">
          <h3>Eigen tags</h3>
          <p className="muted">De monitor doet hier niets bijzonders mee; je kan er wel op filteren en groeperen.</p>
          <ul className="info-tags">
            {others.map(([tag, tagged]) => <TagRow key={tag} tag={tag} guests={tagged} />)}
          </ul>
        </div>
      )}
    </section>
  )
}
