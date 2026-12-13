import type { Guest } from '../sites/site'
import { KNOWN_TAGS } from '../tags/catalogue'
import { guestsWith, otherTags } from '../tags/readTags'

const names = (guests: Guest[]) => guests.map((guest) => guest.name).join(', ')

/** What every tag does, and which machines here have it. */
export function TagList({ guests }: { guests: Guest[] }) {
  const others = otherTags(guests)
  return (
    <section className="card">
      <h2>Tags</h2>
      <p className="muted">
        Tags zet je in Proxmox: klik de machine aan, dan het potloodje naast haar naam bovenaan. De monitor leest ze alleen.
      </p>
      <ul className="info-tags">
        {KNOWN_TAGS.map((known) => {
          const tagged = guestsWith(guests, known)
          return (
            <li key={known.tag} className={tagged.length ? 'info-tags--used' : 'info-tags--unused'}>
              <code>{known.tag}</code>
              <span>{known.does}</span>
              <span className={tagged.length ? 'info-tags__machines' : 'muted'}>{names(tagged) || '–'}</span>
            </li>
          )
        })}
      </ul>
      {others.length > 0 && (
        <>
          <h3>Eigen tags</h3>
          <p className="muted">De monitor doet hier niets bijzonders mee; je kan er wel op filteren en groeperen.</p>
          <ul className="info-tags">
            {others.map(([tag, tagged]) => (
              <li key={tag}><code>{tag}</code><span className="info-tags__machines">{names(tagged)}</span></li>
            ))}
          </ul>
        </>
      )}
    </section>
  )
}
