import { useState } from 'react'
import { useLoaded } from '../useLoaded'
import { ConnectionForm } from './ConnectionForm'
import { ConnectionRow } from './ConnectionRow'
import { deleteConnection, listConnections, type Connection } from './connectionsApi'

/** The Proxmox clusters and servers the monitor reads itself. */
export function ConnectionsSection() {
  const { items, error, reload } = useLoaded(listConnections)
  // Null: no form. 'new': a form for a new one. Else the connection being changed.
  const [editing, setEditing] = useState<Connection | 'new' | null>(null)
  const close = () => setEditing(null)
  const saved = () => {
    close()
    void reload()
  }
  return (
    <section className="card">
      <h2>Proxmox-verbindingen</h2>
      <p className="muted">Clusters en losse servers die de monitor zelf kan bereiken. Gebruik een API-token met de rol PVEAuditor (alleen lezen).</p>
      {error && <p className="alert">{error}</p>}
      {items?.length === 0 && <p className="muted">Nog geen verbindingen.</p>}
      <ul>
        {items?.map((connection) => (
          <ConnectionRow key={connection.id} connection={connection} onEdit={() => setEditing(connection)} onDelete={() => void deleteConnection(connection.id).then(reload)} />
        ))}
      </ul>
      {editing === null ? (
        <div className="actions"><button className="small" onClick={() => setEditing('new')}>Verbinding toevoegen</button></div>
      ) : (
        <ConnectionForm key={editing === 'new' ? 'new' : editing.id} connection={editing === 'new' ? null : editing} onSaved={saved} onCancel={close} />
      )}
    </section>
  )
}
