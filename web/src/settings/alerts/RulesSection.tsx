import { useState } from 'react'
import { useLoaded } from '../useLoaded'
import { listLocations } from '../screens/screensApi'
import type { Rule } from './alerts'
import { deleteRule, listRules } from './alertsApi'
import { RuleForm } from './RuleForm'
import { RuleRow } from './RuleRow'

/** Which problems are mailed, and to whom. */
export function RulesSection() {
  const { items, error, reload } = useLoaded(listRules)
  const { items: locations } = useLoaded(listLocations)
  const [editing, setEditing] = useState<Rule | 'new' | null>(null)
  const saved = () => {
    setEditing(null)
    void reload()
  }
  return (
    <section className="card">
      <h2>Meldregels</h2>
      <p className="muted">Elke regel bepaalt wat gemeld wordt: per mail, naar de webhook of allebei. Een probleem wordt maar één keer gemeld. De pagina en de schermen tonen altijd alles.</p>
      <p className="muted">In Proxmox kan je een VM of container de tag <code>no-alerts</code> geven (nooit een melding) of <code>no-backup</code> (hoeft niet in een back-up).</p>
      {error && <p className="alert">{error}</p>}
      <ul>
        {items?.map((rule) => <RuleRow key={rule.id} rule={rule} onEdit={() => setEditing(rule)} onDelete={() => void deleteRule(rule.id).then(reload)} />)}
      </ul>
      {editing === null ? (
        <div className="actions"><button className="small" onClick={() => setEditing('new')}>Regel toevoegen</button></div>
      ) : (
        <RuleForm key={editing === 'new' ? 'new' : editing.id} rule={editing === 'new' ? null : editing} locations={locations ?? []} onSaved={saved} onCancel={() => setEditing(null)} />
      )}
    </section>
  )
}
