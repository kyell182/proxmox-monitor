// One connection in the list.

import { Tip } from '../../shared/Tip'
import { ConfirmButton } from '../ConfirmButton'
import type { Connection } from './connectionsApi'

interface ConnectionRowProps {
  connection: Connection
  onEdit: () => void
  onDelete: () => void
}

export function ConnectionRow({ connection, onEdit, onDelete }: ConnectionRowProps) {
  return (
    <li className="list-row">
      <strong>{connection.name}</strong>
      {connection.id !== connection.name.toLowerCase() && (
        <Tip text="Het id van deze locatie, zoals andere programma's het gebruiken."><span className="chip">{connection.id}</span></Tip>
      )}
      <span className="muted mono">{connection.urls.join(', ')}</span>
      {!connection.secretReadable && <span className="chip chip--danger">geheim opnieuw invullen</span>}
      <span className="settings__row-end">
        {connection.fromEnvironment ? (
          <span className="chip">uit server/.env</span>
        ) : (
          <>
            <button type="button" className="small" onClick={onEdit}>Wijzigen</button>
            <ConfirmButton label="Verwijderen" question="Verwijderen?" onConfirm={onDelete} />
          </>
        )}
      </span>
    </li>
  )
}
