// The screens and what can be done with them.

import { useState } from 'react'
import { screenLink, type Screen } from '../../screens/screen'
import { ConfirmButton } from '../ConfirmButton'
import { PairTv } from './PairTv'
import { useLoaded } from '../useLoaded'
import { ScreenForm } from './ScreenForm'
import { ScreenLinkNotice } from './ScreenLinkNotice'
import { deleteScreen, issueScreenLink, listLocations, listScreens, readScreenLink } from './screensApi'

interface ScreenRowProps {
  screen: Screen
  onEdit: () => void
  onLink: () => void
  onCopy: () => void
  onDelete: () => void
}

function ScreenRow({ screen, onEdit, onLink, onCopy, onDelete }: ScreenRowProps) {
  const [isPairing, setIsPairing] = useState(false)
  return (
    <li className="list-row">
      <strong>{screen.name}</strong>
      <span className="settings__row-end">
        {screen.canCopyLink && <button type="button" className="small" onClick={() => setIsPairing(!isPairing)}>Tv koppelen</button>}
        {screen.canCopyLink && <button type="button" className="small" onClick={onCopy}>Link kopiëren</button>}
        <ConfirmButton label="Nieuwe link" question="De oude link stopt dan. Doorgaan?" onConfirm={onLink} />
        <button type="button" className="small" onClick={onEdit}>Wijzigen</button>
        <ConfirmButton label="Verwijderen" question="Verwijderen?" onConfirm={onDelete} />
      </span>
      {isPairing && <PairTv screenId={screen.id} />}
    </li>
  )
}

/** What each monitor or tv shows, and the link it is opened with. */
export function ScreensSection() {
  const { items, error, reload } = useLoaded(listScreens)
  const { items: locations } = useLoaded(listLocations)
  const [editing, setEditing] = useState<Screen | 'new' | null>(null)
  const [shown, setShown] = useState<{ name: string; link: string } | null>(null)
  const [failure, setFailure] = useState<string | null>(null)
  const show = async ({ id, name }: Screen, ask: typeof readScreenLink) => {
    try {
      const { token } = await ask(id)
      setShown({ name, link: screenLink(window.location.origin, token) })
      setFailure(null)
      await reload()
    } catch (refused) {
      setFailure((refused as Error).message)
    }
  }
  const saved = (screen: Screen) => {
    const isNew = editing === 'new'
    setEditing(null)
    // A new screen is of no use without its link, so that is made and shown right away.
    if (isNew) void show(screen, issueScreenLink)
    else void reload()
  }
  return (
    <section className="card">
      <h2>Schermen</h2>
      <p className="muted">Een tv of monitor die alleen toont. Geef elk scherm zijn eigen onderdelen en open op elk zijn eigen link.</p>
      <p className="muted">Een tv koppelen: open op de tv <code>{window.location.host}/tv</code>, klik bij het scherm op <strong>Tv koppelen</strong> en typ de code die de tv toont.</p>
      {(error ?? failure) && <p className="alert">{error ?? failure}</p>}
      <ul>
        {items?.map((screen) => (
          <ScreenRow key={screen.id} screen={screen} onEdit={() => setEditing(screen)} onLink={() => void show(screen, issueScreenLink)} onCopy={() => void show(screen, readScreenLink)} onDelete={() => void deleteScreen(screen.id).then(reload)} />
        ))}
      </ul>
      {shown && <ScreenLinkNotice key={shown.link} name={shown.name} link={shown.link} onDone={() => setShown(null)} />}
      {editing === null ? (
        <div className="actions"><button className="small" onClick={() => setEditing('new')}>Scherm toevoegen</button></div>
      ) : (
        <ScreenForm key={editing === 'new' ? 'new' : editing.id} screen={editing === 'new' ? null : editing} locations={locations ?? []} onSaved={saved} onCancel={() => setEditing(null)} />
      )}
    </section>
  )
}
