import { useState } from 'react'
import { screenLink, type Screen } from '../../screens/screen'
import { ConfirmButton } from '../ConfirmButton'
import { useLoaded } from '../useLoaded'
import { ScreenForm } from './ScreenForm'
import { ScreenLinkNotice } from './ScreenLinkNotice'
import { deleteScreen, issueScreenLink, listLocations, listScreens } from './screensApi'

interface ScreenRowProps {
  screen: Screen
  onEdit: () => void
  onLink: () => void
  onDelete: () => void
}

function ScreenRow({ screen, onEdit, onLink, onDelete }: ScreenRowProps) {
  return (
    <li className="list-row">
      <strong>{screen.name}</strong>
      <span className="settings__row-end">
        <ConfirmButton label="Nieuwe link" question="De oude link stopt dan. Doorgaan?" onConfirm={onLink} />
        <button type="button" className="small" onClick={onEdit}>Wijzigen</button>
        <ConfirmButton label="Verwijderen" question="Verwijderen?" onConfirm={onDelete} />
      </span>
    </li>
  )
}

/** What each monitor or tv shows, and the link it is opened with. */
export function ScreensSection() {
  const { items, error, reload } = useLoaded(listScreens)
  const { items: locations } = useLoaded(listLocations)
  const [editing, setEditing] = useState<Screen | 'new' | null>(null)
  const [issued, setIssued] = useState<{ name: string; link: string } | null>(null)
  const link = async ({ id, name }: Screen) => {
    const { token } = await issueScreenLink(id)
    setIssued({ name, link: screenLink(window.location.origin, token) })
  }
  const saved = () => {
    setEditing(null)
    void reload()
  }
  return (
    <section className="card">
      <h2>Schermen</h2>
      <p className="muted">Een tv of monitor die alleen toont. Geef elk scherm zijn eigen onderdelen en open op elk zijn eigen link.</p>
      {error && <p className="alert">{error}</p>}
      <ul>
        {items?.map((screen) => (
          <ScreenRow key={screen.id} screen={screen} onEdit={() => setEditing(screen)} onLink={() => void link(screen)} onDelete={() => void deleteScreen(screen.id).then(reload)} />
        ))}
      </ul>
      {issued && <ScreenLinkNotice key={issued.link} name={issued.name} link={issued.link} onDone={() => setIssued(null)} />}
      {editing === null ? (
        <div className="actions"><button className="small" onClick={() => setEditing('new')}>Scherm toevoegen</button></div>
      ) : (
        <ScreenForm key={editing === 'new' ? 'new' : editing.id} screen={editing === 'new' ? null : editing} locations={locations ?? []} onSaved={saved} onCancel={() => setEditing(null)} />
      )}
    </section>
  )
}
