// Adding, testing and changing a connection.

import type { FormEvent } from 'react'
import { ConnectionFields } from './ConnectionFields'
import type { Connection } from './connectionsApi'
import { useConnectionForm } from './useConnectionForm'

interface ConnectionFormProps {
  /** Null to add a new one. */
  connection: Connection | null
  onSaved: () => void
  onCancel: () => void
}

export function ConnectionForm({ connection, onSaved, onCancel }: ConnectionFormProps) {
  const form = useConnectionForm(connection, onSaved)
  const submit = (event: FormEvent) => {
    event.preventDefault()
    void form.save()
  }
  return (
    <form className="form settings__form" onSubmit={submit}>
      <h3>{connection ? `${connection.name} wijzigen` : 'Nieuwe verbinding'}</h3>
      <ConnectionFields fields={form.fields} isNew={!connection} onChange={form.change} />
      {form.result && <p className={form.result.ok ? 'status settings__ok' : 'alert'} role="status">{form.result.message}</p>}
      <div className="actions">
        <button type="submit" className="primary small" disabled={form.isBusy}>Opslaan</button>
        <button type="button" className="small" disabled={form.isBusy} onClick={form.test}>Verbinding testen</button>
        <button type="button" className="quiet small" onClick={onCancel}>Annuleren</button>
      </div>
    </form>
  )
}
